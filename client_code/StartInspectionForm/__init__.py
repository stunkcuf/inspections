from ._anvil_designer import StartInspectionFormTemplate
from anvil import *
import anvil.server
import anvil.tables as tables
from anvil.tables import app_tables
import datetime

class StartInspectionForm(StartInspectionFormTemplate):
  def __init__(self, **properties):
    self.init_components(**properties)

    # Load facilities into dropdown
    facilities = app_tables.facilities.search()
    self.facility_dropdown.items = [(f['name'], f) for f in facilities]

    # Set inspection types
    self.inspection_type_dropdown.items = [
      ('Weekly Walkthrough', 'weekly'),
      ('Monthly Inspection', 'monthly'),
      ('Seasonal - Summer', 'seasonal_summer'),
      ('Seasonal - Fall', 'seasonal_fall'),
      ('Seasonal - Winter', 'seasonal_winter'),
      ('Seasonal - Spring', 'seasonal_spring')
    ]

  @handle("start_button", "click")
  def start_button_click(self, **event_args):
    # Validate selections
    if not self.facility_dropdown.selected_value:
      alert("Please select a facility")
      return

    if not self.inspection_type_dropdown.selected_value:
      alert("Please select an inspection type")
      return

      # Create new inspection record
    inspection = app_tables.inspections.add_row(
      facility=self.facility_dropdown.selected_value,
      inspection_type=self.inspection_type_dropdown.selected_value,
      inspection_date=datetime.datetime.now().date(),
      completed=False
    )

    # Open the inspection checklist form
    open_form('InspectionForm', inspection=inspection)