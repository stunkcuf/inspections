from ._anvil_designer import RowTemplate1Template
from anvil import *
import anvil.tables as tables
from anvil.tables import app_tables

class RowTemplate1(RowTemplate1Template):
  def __init__(self, **properties):
    self.init_components(**properties)
    self.item = properties.get('item')

    print(f"RowTemplate1 received item: {self.item}")  # Debug

    if self.item:
      try:
        # Try to access the data
        facility_name = self.item['facility']['name']
        inspection_type = self.item['inspection_type'].replace('_', ' ').title()
        inspection_date = self.item['inspection_date'].strftime('%Y-%m-%d') if self.item['inspection_date'] else 'N/A'

        # Count items
        items_count = len(list(app_tables.inspection_items.search(inspection=self.item)))

        # Set labels
        self.label_1.text = facility_name
        self.label_2.text = inspection_type
        self.label_3.text = inspection_date
        self.label_4.text = f"{items_count} items"

        print(f"RowTemplate1 populated: {facility_name}, {inspection_type}")  # Debug

      except Exception as e:
        # If record is deleted, hide this row
        print(f"RowTemplate1 error: {e}")  # Debug
        self.visible = False
    else:
      print("RowTemplate1: No item received")  # Debug