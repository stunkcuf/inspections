from ._anvil_designer import HomeFormTemplate
from anvil import *
import anvil.users
import anvil.server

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

    # Show/hide fleet management button for admin only
    if hasattr(self, 'fleet_management_button'):
      self.fleet_management_button.visible = is_admin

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
          style="warning",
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

  @handle("fleet_management_button", "click")
  def fleet_management_button_click(self, **event_args):
    """Open Fleet Management app in new tab (admin only)"""
    import anvil.js
    anvil.js.window.open('https://narrow-infamous-bee-eater.anvil.app', '_blank')