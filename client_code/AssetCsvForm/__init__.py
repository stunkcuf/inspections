from ._anvil_designer import AssetCsvFormTemplate
from anvil import *
import anvil.media
import anvil.server
import anvil.users


class AssetCsvForm(AssetCsvFormTemplate):
  def __init__(self, **properties):
    self.init_components(**properties)
    self.prepared_file = None
    user = anvil.users.get_user()
    if not user or user['role'] != 'admin':
      open_form('HomeForm')

  @handle('file_loader', 'change')
  def file_selected(self, file, **event_args):
    if not file:
      return
    self.prepared_file = None
    self.export_button.enabled = False
    self.status_label.text = ''
    self.file_loader.enabled = False
    try:
      info = anvil.server.call('prepare_asset_csv', file)
      self.prepared_file = info['file']
      self.export_button.enabled = True
      self.status_label.text = (
        f"{info['assets']} assets across {info['locations']} locations. "
        f"{info['missing_serials']} have a blank serial number."
      )
    except Exception as error:
      alert(str(error), title='Asset CSV could not be read')
    finally:
      self.file_loader.clear()
      self.file_loader.enabled = True

  @handle('export_button', 'click')
  def export_click(self, **event_args):
    if self.prepared_file:
      anvil.media.download(self.prepared_file)

  @handle('home_button', 'click')
  def home_click(self, **event_args):
    open_form('HomeForm')
