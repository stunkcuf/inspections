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
        items_count = len(list(app_tables.inspection_items.search(inspection=self.item)))
        inspector_name = self.item['inspector']['email'] if self.item.get('inspector') else "N/A"

        self.facility_label.text = self.item['facility']['name']
        self.inspection_type_label.text = self.item['inspection_type'].replace('_', ' ').title()
        self.date_label.text = self.item['inspection_date'].strftime('%Y-%m-%d') if self.item['inspection_date'] else 'N/A'
        self.items_count_label.text = str(items_count)
      except Exception as e:
        # Handle deleted rows
        self.facility_label.text = "Deleted"
        self.inspection_type_label.text = ""
        self.date_label.text = ""
        self.items_count_label.text = ""