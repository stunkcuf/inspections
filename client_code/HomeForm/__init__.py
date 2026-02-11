from ._anvil_designer import HomeFormTemplate
from anvil import *
import anvil.users
import anvil.server
import anvil.tables as tables
from anvil.tables import app_tables  # ADDED THIS LINE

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

    # Show incomplete inspections
    try:
      incomplete = anvil.server.call('get_incomplete_inspections', self.user)

      if incomplete:
        msg = f"⚠️ You have {len(incomplete)} incomplete inspection(s):\n\n"
        for insp in incomplete:
          facility = insp['facility']['name']
          insp_type = insp['inspection_type'].replace('_', ' ').title()
          date = insp['inspection_date'].strftime('%m/%d/%Y') if insp['inspection_date'] else 'Unknown'

          # Count how many items were saved
          items_saved = len(list(app_tables.inspection_items.search(inspection=insp)))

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

        # Store incomplete inspections for later
        self.incomplete_inspections = incomplete
      else:
        # Hide resume button if no incomplete inspections
        if hasattr(self, 'resume_inspection_button'):
          self.resume_inspection_button.visible = False
        self.incomplete_inspections = []

    except Exception as e:
      print(f"Error loading incomplete inspections: {e}")
      self.incomplete_inspections = []

    # Show pending assignments notification
    try:
      pending = anvil.server.call('get_my_assignments', self.user)

      # Filter to only pending and overdue
      pending = [p for p in pending if p['status'] in ['pending', 'overdue']]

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

        Notification(
          msg,
          timeout=20,
          style="info",
          title="Action Required – Pending Tasks"
        ).show()
    except Exception as e:
      print(f"Error loading assignments: {e}")

  @handle("inspection_button", "click")
  def inspection_button_click(self, **event_args):
    open_form('StartInspectionForm')

  @handle("dashboard_button", "click")
  def dashboard_button_click(self, **event_args):
    open_form('LeadershipDashboard')

  @handle("logout_button", "click")
  def logout_button_click(self, **event_args):
    anvil.users.logout()
    open_form('HomeForm')

  @handle("asset_management_button", "click")
  def asset_management_button_click(self, **event_args):
    """Open Asset Management app (admin only)"""
    import anvil.js
    anvil.js.window.open('https://narrow-infamous-bee-eater.anvil.app', '_blank')

  @handle("resume_inspection_button", "click")
  def resume_inspection_button_click(self, **event_args):
    """Show list of incomplete inspections to resume"""
    if not self.incomplete_inspections:
      alert("No incomplete inspections found")
      return

    # If only one, resume it directly
    if len(self.incomplete_inspections) == 1:
      self.resume_inspection(self.incomplete_inspections[0])
      return

    # Multiple incomplete - let user choose
    choices = []
    for insp in self.incomplete_inspections:
      facility = insp['facility']['name']
      insp_type = insp['inspection_type'].replace('_', ' ').title()
      date = insp['inspection_date'].strftime('%m/%d/%Y') if insp['inspection_date'] else 'Unknown'
      items_saved = len(list(app_tables.inspection_items.search(inspection=insp)))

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
    items_saved = len(list(app_tables.inspection_items.search(inspection=inspection)))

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

  @handle("debug_button", "click")
  def debug_button_click(self, **event_args):
    """Debug incomplete inspections"""
    # Check all inspections for this user
    all_inspections = list(app_tables.inspections.search(inspector=self.user))

    msg = f"Total inspections for {self.user['email']}: {len(all_inspections)}\n\n"

    for insp in all_inspections:
      facility = insp['facility']['name']
      insp_type = insp['inspection_type']
      completed = insp['completed']
      date = insp['inspection_date']
      items_count = len(list(app_tables.inspection_items.search(inspection=insp)))

      msg += f"• {facility} - {insp_type}\n"
      msg += f"  Date: {date}\n"
      msg += f"  Completed: {completed}\n"
      msg += f"  Items saved: {items_count}\n\n"

    alert(msg, large=True, title="Debug Info")