from ._anvil_designer import RowTemplate2Template
from anvil import *
import anvil.server


class RowTemplate2(RowTemplate2Template):
  def __init__(self, **properties):
    self.init_components(**properties)
    item = self.item
    if not item:
      return
    self.facility_label.text = item['facility']
    self.item_label.text = item['item']
    self.notes_label.text = item['notes']
    self.notes_label.visible = bool(item['notes'])
    self.status_label.text = item['status'].replace('_', ' ').capitalize()
    self.status_label.role = ['finding-status', 'finding-' + item['status']]
    self.photo_button.visible = item['has_photo']
    self.resolve_button.visible = item['admin'] and item['status'] != 'good'
    self.actions.visible = self.photo_button.visible or self.resolve_button.visible

  @handle('photo_button', 'click')
  def photo_button_click(self, **event_args):
    self.photo_button.enabled = False
    try:
      photo = anvil.server.call('dashboard_photo', self.item['id'])
      if photo is None:
        alert('This finding no longer has a photo.')
        return
      image = Image(source=photo, height=430, display_mode='shrink_to_fit')
      alert(image, title='Finding photo', large=True, buttons=[('Close', None)])
    except Exception as error:
      alert(str(error), title='Could not load photo')
    finally:
      self.photo_button.enabled = True

  @handle('resolve_button', 'click')
  def resolve_button_click(self, **event_args):
    note = TextArea(placeholder='Work order number or resolution details', height=92)
    if not alert(note, title='Resolve finding', buttons=[('Cancel', False), ('Resolve', True)]):
      return
    if not (note.text or '').strip():
      alert('Enter a work order number or resolution details.')
      return
    try:
      anvil.server.call('resolve_dashboard_finding', self.item['id'], note.text)
      self.parent.raise_event('x-record-changed')
      Notification('Finding resolved.', style='success').show()
    except Exception as error:
      alert(str(error), title='Could not resolve finding')
