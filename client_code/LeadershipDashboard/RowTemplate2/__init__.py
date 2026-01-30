from ._anvil_designer import RowTemplate2Template
from anvil import *

class RowTemplate2(RowTemplate2Template):
  def __init__(self, **properties):
    self.init_components(**properties)
    self.item = properties.get('item')

    if self.item:
      try:
        self.facility_label.text = self.item['inspection']['facility']['name']
        self.item_label.text = self.item['template_item']['item_description']
        self.status_label.text = self.item['status'].replace('_', ' ').title()
        self.notes_label.text = self.item['notes'] or 'N/A'
      except Exception as e:
        # Handle deleted rows
        self.facility_label.text = "Deleted"
        self.item_label.text = "Record no longer available"
        self.status_label.text = ""
        self.notes_label.text = ""