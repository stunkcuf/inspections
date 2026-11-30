from ._anvil_designer import AssetCsvFormTemplate
from anvil import *
import anvil.media
import anvil.server
import anvil.users


class AssetCsvForm(AssetCsvFormTemplate):
  def __init__(self, **properties):
    self.init_components(**properties)
    user = anvil.users.get_user()
    if not user or user['role'] != 'admin':
      open_form('HomeForm')

  @handle('file_loader', 'change')
  def file_selected(self, file, **event_args):
    if not file:
      return
    self.file_loader.enabled = False
    try:
      info = anvil.server.call('asset_csv_preview', file)
      message = (
        f"{info['incoming']} incoming assets across {info['locations']} locations. "
        f"{info['missing_serials']} have a blank serial number.\n\n"
        f"Importing will replace all {info['existing']} assets currently stored in this app. "
        "The ticket system is unaffected."
      )
      if confirm(message, title='Import asset CSV'):
        count = anvil.server.call('replace_asset_csv', file)
        self.status_label.text = f'{count} assets imported.'
    except Exception as error:
      alert(str(error), title='Asset CSV could not be imported')
    finally:
      self.file_loader.clear()
      self.file_loader.enabled = True

  @handle('export_button', 'click')
  def export_click(self, **event_args):
    anvil.media.download(anvil.server.call('export_asset_csv'))

  @handle('home_button', 'click')
  def home_click(self, **event_args):
    open_form('HomeForm')
