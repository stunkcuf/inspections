from ._anvil_designer import RowTemplate2Template
from anvil import *

class RowTemplate2(RowTemplate2Template):
  def __init__(self, **properties):
    self.init_components(**properties)
    self.item = properties.get('item')

    print(f"RowTemplate2 received item: {self.item}")  # Debug

    if self.item:
      try:
        # Try to access the data
        facility_name = self.item['inspection']['facility']['name']
        item_description = self.item['template_item']['item_description']
        status = self.item['status'].replace('_', ' ').title()
        notes = self.item['notes'] or 'No notes'

        # Set labels
        self.label_1.text = facility_name
        self.label_2.text = item_description
        self.label_3.text = status
        self.label_4.text = notes

        # Color code the status
        if self.item['status'] == 'urgent':
          self.label_3.foreground = "#ef4444"
          self.label_3.bold = True
        elif self.item['status'] == 'needs_attention':
          self.label_3.foreground = "#f59e0b"
          self.label_3.bold = True
        else:
          self.label_3.foreground = "#10b981"

        print(f"RowTemplate2 populated: {facility_name}, {status}")  # Debug

      except Exception as e:
        # If record is deleted, hide this row
        print(f"RowTemplate2 error: {e}")  # Debug
        self.visible = False
    else:
      print("RowTemplate2: No item received")  # Debug