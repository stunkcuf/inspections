from ._anvil_designer import AssignInspectionFormTemplate
from anvil import *
import anvil.server

class AssignInspectionForm(AssignInspectionFormTemplate):
  def __init__(self, **properties):
    self.init_components(**properties)

    self.assign_button.enabled = False

  def form_show(self, **event_args):
    if self.assign_button.enabled:
      return
    self.load_status.text = 'Loading assignment options…'
    try:
      options = anvil.server.call('assignment_options')
      self.users_dropdown.items = [('Select an inspector', None)] + options['users']
      self.facility_dropdown.items = [('Select a facility', None)] + options['facilities']
      self.inspection_type_dropdown.items = [('Select an inspection type', None)] + options['types']
      self.assign_button.enabled = True
      self.load_status.text = ''
    except Exception as error:
      self.load_status.text = str(error)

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