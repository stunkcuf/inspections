from ._anvil_designer import AssignInspectionFormTemplate
from anvil import *
import anvil.server
import anvil.users

class AssignInspectionForm(AssignInspectionFormTemplate):
  def __init__(self, **properties):
    self.init_components(**properties)
    current_user = anvil.users.get_user()
    if not current_user or current_user['role'] != 'admin':
      alert("Only admins can assign tasks")
      open_form('LeadershipDashboard')
      return

      # Users dropdown
    self.users_dropdown.items = [(u['email'], u) for u in anvil.users.search()]

    # Facilities dropdown
    facilities = anvil.server.call('get_all_facilities')
    self.facility_dropdown.items = [(f['name'], f) for f in facilities]

    # Inspection type dropdown
    self.inspection_type_dropdown.items = [
      ('Weekly Walkthrough', 'weekly'),
      ('Monthly Inspection', 'monthly'),
      ('Seasonal - Summer', 'seasonal_summer'),
      ('Seasonal - Fall', 'seasonal_fall'),
      ('Seasonal - Winter', 'seasonal_winter'),
      ('Seasonal - Spring', 'seasonal_spring')
    ]

  def assign_button_click(self, **event_args):
    if not all([
      self.users_dropdown.selected_value,
      self.facility_dropdown.selected_value,
      self.inspection_type_dropdown.selected_value,
      self.due_date_picker.date
    ]):
      alert("Please fill all required fields")
      return

    anvil.server.call(
      'assign_inspection',
      self.users_dropdown.selected_value,
      self.facility_dropdown.selected_value,
      self.inspection_type_dropdown.selected_value,
      self.due_date_picker.date,
      self.notes_area.text
    )
    Notification("Task assigned successfully", style="success").show()
    open_form('LeadershipDashboard')

  def cancel_button_click(self, **event_args):
    open_form('LeadershipDashboard')