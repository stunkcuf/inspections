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

        # Show welcome message and logout button
    self.welcome_label.text = f"Welcome, {self.user['email']}!"
    self.logout_button.visible = True

    # Check for and display pending inspection assignments
    pending = anvil.server.call('get_pending_assignments', self.user)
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
        timeout=20000,  # long enough to read
        style="warning",
        title="Action Required – Pending Tasks"
      ).show()

  def inspection_button_click(self, **event_args):
    open_form('StartInspectionForm')

  def dashboard_button_click(self, **event_args):
    open_form('LeadershipDashboard')

  def logout_button_click(self, **event_args):
    anvil.users.logout()
    open_form('HomeForm')