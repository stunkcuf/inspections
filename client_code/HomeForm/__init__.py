from ._anvil_designer import HomeFormTemplate
from anvil import *
import anvil.users
import anvil.server
import anvil.tables as tables
from anvil.tables import app_tables

class HomeForm(HomeFormTemplate):
  def __init__(self, **properties):
    self.init_components(**properties)

    # Get current user or force login
    self.user = anvil.users.get_user()
    if not self.user:
      anvil.users.login_with_form()
      self.user = anvil.users.get_user()
      if not self.user:
        self.welcome_label.text = "Please log in to continue"
        self.inspection_button.visible = False
        self.dashboard_button.visible = False
        self.logout_button.visible = False
        return

    # User is logged in
    self.welcome_label.text = f"Welcome, {self.user['email']}!"
    self.logout_button.visible = True

    # Check if user is admin and show/hide admin buttons
    is_admin = False
    if self.user:
      try:
        is_admin = self.user['role'] == 'admin'
      except:
        is_admin = False

    # Show/hide asset management button for admin only
    if hasattr(self, 'asset_management_button'):
      self.asset_management_button.visible = is_admin

    # Show/hide populate buttons for admin only
    if hasattr(self, 'populate_facilities_corrected_button'):
      self.populate_facilities_corrected_button.visible = is_admin
    if hasattr(self, 'button_update_types_click'):
      self.button_update_types_click.visible = is_admin

    # ═══════════════════════════════════════════════════════════
    # INCOMPLETE INSPECTIONS
    # ═══════════════════════════════════════════════════════════
    try:
      incomplete_data = anvil.server.call('get_incomplete_inspections', self.user)

      # Store complete data structure instead of just inspections
      self.incomplete_data = incomplete_data

      if incomplete_data:
        msg = f"⚠️ You have {len(incomplete_data)} incomplete inspection(s):\n\n"

        for data in incomplete_data:
          insp = data['inspection']
          items_saved = data['items_saved']

          facility = insp['facility']['name']
          insp_type = insp['inspection_type'].replace('_', ' ').title()
          date = insp['inspection_date'].strftime('%m/%d/%Y') if insp['inspection_date'] else 'Unknown'

          msg += f"• {facility} - {insp_type} ({date}) - {items_saved} items saved\n"

        msg += "\nClick 'Resume Inspection' below to continue where you left off."

        Notification(
          msg,
          timeout=0,  # Don't auto-close
          style="warning",
          title="Incomplete Inspections Found"
        ).show()

        # Show resume button
        if hasattr(self, 'resume_inspection_button'):
          self.resume_inspection_button.visible = True
      else:
        # Hide resume button if no incomplete inspections
        if hasattr(self, 'resume_inspection_button'):
          self.resume_inspection_button.visible = False
        self.incomplete_data = []

    except Exception as e:
      alert(f"Error loading incomplete inspections: {str(e)}")
      self.incomplete_data = []

    # ═══════════════════════════════════════════════════════════
    # PENDING ASSIGNMENTS
    # ═══════════════════════════════════════════════════════════
    try:
      pending = anvil.server.call('get_my_assignments', self.user)

      # Filter to only pending and overdue
      pending = [p for p in pending if p['status'] in ['pending', 'overdue']]

      # Store pending assignments for "Start Assignment" button
      self.pending_assignments = pending

      if pending:
        urgent = [t for t in pending if t['inspection_type'].startswith(('monthly', 'seasonal'))]
        regular = [t for t in pending if t not in urgent]

        msg = "Pending Inspections:\n\n"
        if urgent:
          msg += "High priority (monthly/seasonal – must be completed):\n"
          for t in urgent:
            msg += f"• {t['facility']['name']} – {t['inspection_type'].replace('_', ' ').title()} – due {t['due_date']}\n"
          msg += "\n"
        if regular:
          msg += "Regular (weekly – do if you're already on site):\n"
          for t in regular:
            msg += f"• {t['facility']['name']} – {t['inspection_type'].replace('_', ' ').title()} – due {t['due_date']}\n"

        msg += "\nClick 'Start Assignment' below to begin."

        Notification(
          msg,
          timeout=20,
          style="info",
          title="Action Required – Pending Tasks"
        ).show()

        # Show "Start Assignment" button if pending tasks exist
        if hasattr(self, 'start_assignment_button'):
          self.start_assignment_button.visible = True
      else:
        # Hide button if no assignments
        if hasattr(self, 'start_assignment_button'):
          self.start_assignment_button.visible = False
        self.pending_assignments = []

    except Exception as e:
      print(f"Error loading assignments: {e}")
      self.pending_assignments = []

  # ═══════════════════════════════════════════════════════════
  # NAVIGATION BUTTONS
  # ═══════════════════════════════════════════════════════════

  @handle("inspection_button", "click")
  def inspection_button_click(self, **event_args):
    """Start new inspection"""
    open_form('StartInspectionForm')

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
    """Open Asset Management app (admin only)"""
    import anvil.js
    anvil.js.window.open('https://narrow-infamous-bee-eater.anvil.app', '_blank')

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
    if not self.incomplete_data:
      alert("No incomplete inspections found")
      return

    # If only one, resume it directly
    if len(self.incomplete_data) == 1:
      self.resume_inspection(self.incomplete_data[0]['inspection'])
      return

    # Use stored data instead of re-fetching
    choices = []
    for data in self.incomplete_data:
      insp = data['inspection']
      items_saved = data['items_saved']  # Use stored count

      facility = insp['facility']['name']
      insp_type = insp['inspection_type'].replace('_', ' ').title()
      date = insp['inspection_date'].strftime('%m/%d/%Y') if insp['inspection_date'] else 'Unknown'

      label = f"{facility} - {insp_type} ({date}) - {items_saved} items saved"
      choices.append((label, insp))

    choices.append(("Cancel", None))

    selected = alert(
      content="Which inspection would you like to resume?",
      buttons=choices,
      title="Resume Incomplete Inspection"
    )

    if selected:
      self.resume_inspection(selected)

  def resume_inspection(self, inspection):
    """Resume an incomplete inspection"""
    # Confirm they want to resume
    facility = inspection['facility']['name']
    insp_type = inspection['inspection_type'].replace('_', ' ').title()

    # Find items count from stored data
    items_saved = 0
    for data in self.incomplete_data:
      if data['inspection'] == inspection:
        items_saved = data['items_saved']
        break

    msg = f"Resume inspection:\n\n{facility} - {insp_type}\n\n{items_saved} items already saved.\n\nYou can continue where you left off or delete and start over."

    choice = alert(
      content=msg,
      buttons=[
        ("▶️ Resume", "resume"),
        ("🗑️ Delete & Start Over", "delete"),
        ("Cancel", "cancel")
      ],
      title="Resume Inspection"
    )

    if choice == "resume":
      # Open inspection form with existing inspection
      open_form('InspectionForm', inspection=inspection)

    elif choice == "delete":
      if confirm("Are you sure you want to delete this incomplete inspection? All saved items will be lost."):
        anvil.server.call('delete_incomplete_inspection', inspection)
        Notification("Incomplete inspection deleted", style="success", timeout=3).show()
        # Refresh home form
        open_form('HomeForm')

  # ═══════════════════════════════════════════════════════════
  # ADMIN DATA POPULATION BUTTONS
  # ═══════════════════════════════════════════════════════════

  @handle("populate_facilities_corrected_button", "click")
  def populate_facilities_corrected_button_click(self, **event_args):
    """Populate all facilities into database"""
    if not anvil.server.call('is_user_admin', self.user):
      alert("Only administrators can populate facility data")
      return

    if not confirm(
      "This will add/update facilities in the database.\n\n"
      "Existing facilities will be updated.\n"
      "New facilities will be added.\n\n"
      "Continue?",
      title="Populate Facilities"
    ):
      return

    try:
      with Notification("Populating facilities...", style="info", timeout=None):
        result = anvil.server.call('populate_facilities_corrected')

      Notification(result, style="success", timeout=5).show()

      if confirm("Facilities populated successfully!\n\nHide this button to prevent accidental clicks?"):
        self.populate_facilities_corrected_button.visible = False

    except Exception as e:
      alert(f"Error populating facilities: {str(e)}", title="Error")

  @handle("button_update_types_click", "click")
  def button_update_types_clic_click(self, **event_args):
    """Update facility types for existing facilities"""
    if not anvil.server.call('is_user_admin', self.user):
      alert("Only administrators can update facility types")
      return

    if not confirm(
      "This will update facility types for existing facilities.\n\n"
      "This is used to fix facility types if they were set incorrectly.\n\n"
      "Continue?",
      title="Update Facility Types"
    ):
      return

    try:
      with Notification("Updating facility types...", style="info", timeout=None):
        result = anvil.server.call('update_facility_types')

      Notification(result, style="success", timeout=5).show()

    except Exception as e:
      alert(f"Error updating facility types: {str(e)}", title="Error")

  @handle("fleet_management_button", "click")
  def fleet_management_button_click(self, **event_args):
    """This method is called when the button is clicked"""
    pass
