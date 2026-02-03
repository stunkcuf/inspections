from ._anvil_designer import RowTemplate1Template
from anvil import *
import anvil.tables as tables
from anvil.tables import app_tables

class RowTemplate1(RowTemplate1Template):
  def __init__(self, **properties):
    self.init_components(**properties)
    self.item = properties.get('item')

    if self.item:
      try:
        # Get data from inspection
        facility_name = self.item['facility']['name']
        inspection_type = self.item['inspection_type'].replace('_', ' ').title()
        inspection_date = self.item['inspection_date'].strftime('%Y-%m-%d') if self.item['inspection_date'] else 'N/A'

        # Count items
        items_count = len(list(app_tables.inspection_items.search(inspection=self.item)))

        # Set labels with correct names
        self.facility_label.text = facility_name
        self.inspection_type_label.text = inspection_type
        self.date_label.text = inspection_date
        self.items_count_label.text = f"{items_count} items"

      except Exception as e:
        print(f"RowTemplate1 error: {e}")
        self.visible = False