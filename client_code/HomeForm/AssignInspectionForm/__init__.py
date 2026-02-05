from ._anvil_designer import AssignInspectionFormTemplate
from anvil import *
import anvil.server
import anvil.users

class AssignInspectionForm(AssignInspectionFormTemplate):
  def __init__(self, **properties):
    self.init_components(**properties)

    # Check if user is admin
    current_user = anvil.users.get_user()
    is_admin = False

    if current_user:
      try:
        is_admin = current_user['role'] == 'admin'
      except:
        is_admin = False

    if not current_user or not is_admin:
      alert("Only admins can assign tasks")
      open_form('LeadershipDashboard')
      return

    # Load users dropdown
    self.users_dropdown.items = anvil.server.call('get_all_users')

    # Load facilities dropdown
    facilities = anvil.server.call('get_all_facilities')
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

  @handle("assign_button", "click")
  def assign_button_click(self, **event_args):
    if not all([
      self.users_dropdown.selected_value,
      self.facility_dropdown.selected_value,
      self.inspection_type_dropdown.selected_value,
      self.due_date_picker.date
    ]):
      alert("Please fill in all required fields (user, facility, type, due date)")
      return

    try:
      anvil.server.call(
        'assign_inspection',
        self.users_dropdown.selected_value,
        self.facility_dropdown.selected_value,
        self.inspection_type_dropdown.selected_value,
        self.due_date_picker.date,
        self.notes_area.text
      )
      Notification("Inspection task assigned successfully", style="success", timeout=4).show()
      open_form('LeadershipDashboard')
    except Exception as e:
      alert(f"Error assigning task: {str(e)}")

  @handle("cancel_button", "click")
  def cancel_button_click(self, **event_args):
    open_form('LeadershipDashboard')