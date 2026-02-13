from ._anvil_designer import StartInspectionFormTemplate
from anvil import *
import anvil.server
import anvil.tables as tables
from anvil.tables import app_tables
import anvil.users
import datetime

class StartInspectionForm(StartInspectionFormTemplate):
  def __init__(self, assignment=None, **properties):
    """Initialize start inspection form
    
    Args:
        assignment: Optional assignment to pre-populate form with
    """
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

    # Set inspection types - ONLY types with templates
    self.inspection_type_dropdown.items = [
      ('Weekly Walkthrough', 'weekly'),
      ('Monthly Inspection', 'monthly'),
      ('Seasonal - Summer', 'seasonal_summer'),
      ('Seasonal - Fall', 'seasonal_fall'),
      ('Seasonal - Winter', 'seasonal_winter'),
      ('Seasonal - Spring', 'seasonal_spring'),
    ]

    # Pre-populate from assignment if provided
    self.assignment = assignment
    if assignment:
      self.facility_dropdown.selected_value = assignment['facility']
      self.inspection_type_dropdown.selected_value = assignment['inspection_type']
      self.start_button.text = "▶️ Start Assignment"

      # Disable dropdowns so user can't change assignment details
      self.facility_dropdown.enabled = False
      self.inspection_type_dropdown.enabled = False

      # Show assignment info
      due_date = assignment['due_date'].strftime('%m/%d/%Y') if assignment['due_date'] else 'No due date'
      Notification(
        f"Starting assignment:\n{assignment['facility']['name']} - {assignment['inspection_type'].replace('_', ' ').title()}\nDue: {due_date}",
        style="info",
        timeout=5
      ).show()

  @handle("start_button", "click")
  def start_button_click(self, **event_args):
    """Start inspection - creates inspection record and opens checklist"""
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
      inspector=self.user,
      completed=False
    )

    # Open inspection form with assignment context
    if self.assignment:
      open_form('InspectionForm', inspection=inspection, assignment=self.assignment)
    else:
      open_form('InspectionForm', inspection=inspection)

  @handle("home_button", "click")
  def home_button_click(self, **event_args):
    """Go to home"""
    open_form('HomeForm')

  @handle("dashboard_button", "click")
  def dashboard_button_click(self, **event_args):
    """Go to dashboard"""
    open_form('LeadershipDashboard')