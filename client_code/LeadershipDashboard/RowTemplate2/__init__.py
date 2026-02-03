from ._anvil_designer import RowTemplate2Template
from anvil import *

class RowTemplate2(RowTemplate2Template):
  def __init__(self, **properties):
    self.init_components(**properties)
    self.item = properties.get('item')

    if self.item:
      try:
        # Get data from inspection item
        facility_name = self.item['inspection']['facility']['name']
        item_description = self.item['template_item']['item_description']
        status = self.item['status'].replace('_', ' ').title()
        notes = self.item['notes'] or 'No notes'

        # Set labels with correct names
        self.facility_label.text = facility_name
        self.item_label.text = item_description
        self.status_label.text = status
        self.notes_label.text = notes

        # Color code the status
        if self.item['status'] == 'urgent':
          self.status_label.foreground = "#ef4444"
          self.status_label.bold = True
        elif self.item['status'] == 'needs_attention':
          self.status_label.foreground = "#f59e0b"
          self.status_label.bold = True
        else:
          self.status_label.foreground = "#10b981"

      except Exception as e:
        print(f"RowTemplate2 error: {e}")
        self.visible = False