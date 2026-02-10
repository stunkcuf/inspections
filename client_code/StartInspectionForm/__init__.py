from ._anvil_designer import StartInspectionFormTemplate
from anvil import *
import anvil.server
import anvil.tables as tables
from anvil.tables import app_tables
import anvil.users
import datetime

class StartInspectionForm(StartInspectionFormTemplate):
  def __init__(self, **properties):
    self.init_components(**properties)

    # Require login
    self.user = anvil.users.get_user()
    if not self.user:
      anvil.users.login_with_form()
      self.user = anvil.users.get_user()
      if not self.user:
        open_form('HomeForm')
        return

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
      ('Seasonal - Spring', 'seasonal_spring'),
      ('Spring Deep Clean (Annual)', 'spring_deep_clean'),
      ('Fall Winter Prep (Annual)', 'fall_winter_prep'),
      ('Winter Safety (Monthly)', 'winter_safety_monthly'),
      ('Kitchen Food Safety (Monthly)', 'kitchen_food_safety'),
      ('Event Inspection', 'event_inspection'),
      ('Storm Damage Assessment', 'storm_damage')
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

    # Create new inspection record WITH USER
    inspection = app_tables.inspections.add_row(
      facility=self.facility_dropdown.selected_value,
      inspection_type=self.inspection_type_dropdown.selected_value,
      inspection_date=datetime.datetime.now().date(),
      inspector=self.user,
      completed=False
    )

    # Open the inspection checklist form
    open_form('InspectionForm', inspection=inspection)

  @handle("home_button", "click")
  def home_button_click(self, **event_args):
    """Go to home"""
    open_form('HomeForm')

  @handle("dashboard_button", "click")
  def dashboard_button_click(self, **event_args):
    """Go to dashboard"""
    open_form('LeadershipDashboard')