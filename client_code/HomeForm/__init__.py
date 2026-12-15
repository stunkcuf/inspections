from ._anvil_designer import HomeFormTemplate
from anvil import *
import anvil.users
import anvil.server
from ..staff_enrollment_ui import enrollment_button

class HomeForm(HomeFormTemplate):
  def __init__(self, **properties):
    self.init_components(**properties)

    self.user = anvil.users.get_user() or anvil.users.login_with_form()
    access_button = enrollment_button(self.user)
    if access_button is not None:
      self.add_component(access_button)
    self.incomplete_data = []
    self.pending_assignments = []
    if not self.user:
      self.welcome_label.text = 'Sign in to start or resume an inspection.'
      self.inspection_button.text = 'Sign in'
      self.dashboard_button.visible = False
      self.logout_button.visible = False
      return

    self.welcome_label.text = self.user['name'] or self.user['email']
    self.asset_management_button.visible = self.user['role'] == 'admin'
    self.inventory_button.visible = self.asset_management_button.visible
    try:
      self.incomplete_data = anvil.server.call('get_incomplete_inspections', self.user)
      self.pending_assignments = [
        row for row in anvil.server.call('get_my_assignments', self.user)
        if row['status'] in ('pending', 'overdue')
      ]
    except Exception:
      Notification('Unable to load some drafts or assignments. Reload Home to try again.', style='warning').show()

    if self.incomplete_data:
      self.resume_inspection_button.text = f'Resume draft ({len(self.incomplete_data)})'
      self.resume_inspection_button.visible = True
    if self.pending_assignments:
      self.start_assignment_button.text = f'Start assignment ({len(self.pending_assignments)})'
      self.start_assignment_button.visible = True

  # ═══════════════════════════════════════════════════════════
  # NAVIGATION BUTTONS
  # ═══════════════════════════════════════════════════════════

  @handle("inspection_button", "click")
  def inspection_button_click(self, **event_args):
    """Start new inspection"""
    open_form('StartInspectionForm' if self.user else 'HomeForm')

  @handle("dashboard_button", "click")
  def dashboard_button_click(self, **event_args):
    """Go to dashboard"""
    open_form('LeadershipDashboard')

  @handle("logout_button", "click")
  def logout_button_click(self, **event_args):
    """Log out user"""
    anvil.users.logout()
    open_form('HomeForm')

  @handle("asset_management_button", "click")
  def asset_management_button_click(self, **event_args):
    open_form('AssetCsvForm')

  # ═══════════════════════════════════════════════════════════
  # START ASSIGNMENT BUTTON
  # ═══════════════════════════════════════════════════════════

  @handle("start_assignment_button", "click")
  def start_assignment_button_click(self, **event_args):
    """Let user select and start a pending assignment"""
    if not self.pending_assignments:
      alert("No pending assignments found")
      return

    # If only one assignment, start it directly
    if len(self.pending_assignments) == 1:
      open_form('StartInspectionForm', assignment=self.pending_assignments[0])
      return

    # Multiple assignments - let user choose
    choices = []
    for a in self.pending_assignments:
      facility = a['facility']['name']
      insp_type = a['inspection_type'].replace('_', ' ').title()
      due_date = a['due_date'].strftime('%m/%d/%Y') if a['due_date'] else 'No due date'

      label = f"{facility} - {insp_type} (Due: {due_date})"
      choices.append((label, a))

    choices.append(("Cancel", None))

    selected = alert(
      content="Which assignment would you like to start?",
      buttons=choices,
      title="Start Assignment"
    )

    if selected:
      open_form('StartInspectionForm', assignment=selected)

  # ═══════════════════════════════════════════════════════════
  # RESUME INSPECTION BUTTON
  # ═══════════════════════════════════════════════════════════

  @handle("resume_inspection_button", "click")
  def resume_inspection_button_click(self, **event_args):
    """Show list of incomplete inspections to resume"""
    choices = []
    for data in self.incomplete_data:
      inspection = data['inspection']
      facility = inspection['facility']['name']
      name = inspection['inspection_type'].replace('_', ' ').title()
      date = inspection['inspection_date']
      label = ' · '.join(str(value) for value in (facility, name, date) if value)
      choices.append((label, inspection))
    if len(choices) == 1:
      selected = choices[0][1]
    elif choices:
      selected = alert('Choose a draft to resume.', title='Resume inspection',
                       buttons=choices + [('Cancel', None)])
    else:
      return
    if selected:
      open_form('InspectionForm', inspection=selected)

  @handle('inventory_button', 'click')
  def inventory_button_click(self, **event_args):
    import anvil.js
    anvil.js.window.open('https://narrow-infamous-bee-eater.anvil.app', '_blank')
