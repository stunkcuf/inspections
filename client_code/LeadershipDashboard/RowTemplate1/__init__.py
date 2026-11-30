from ._anvil_designer import RowTemplate1Template
from anvil import *
import anvil.server


class RowTemplate1(RowTemplate1Template):
  def __init__(self, **properties):
    self.init_components(**properties)
    item = self.item
    if not item:
      return
    self.facility_label.text = item['facility']
    self.details_label.text = f"{item['type']} · {item['date'] or 'Date unavailable'} · {item['count']} items"
    self.delete_button.visible = item['admin']

  @handle('delete_button', 'click')
  def delete_button_click(self, **event_args):
    if not confirm(f"Delete this inspection and its {self.item['count']} checklist items?"):
      return
    try:
      anvil.server.call('delete_dashboard_inspection', self.item['id'])
      self.parent.raise_event('x-record-changed')
      Notification('Inspection deleted.', style='success').show()
    except Exception as error:
      alert(str(error), title='Could not delete inspection')
