from ._anvil_designer import HomeFormTemplate
from anvil import *
import anvil.users

class HomeForm(HomeFormTemplate):
  def __init__(self, **properties):
    self.init_components(**properties)

    # Check if user is logged in
    self.user = anvil.users.get_user()

    if not self.user:
      # Show login form
      anvil.users.login_with_form()
      self.user = anvil.users.get_user()

      # If still no user (they cancelled), show message
      if not self.user:
        self.welcome_label.text = "Please log in to continue"
        self.inspection_button.visible = False
        self.dashboard_button.visible = False
        self.logout_button.visible = False
        return

        # User is logged in
    self.welcome_label.text = f"Welcome, {self.user['email']}!"
    self.logout_button.visible = True

  @handle("inspection_button", "click")
  def inspection_button_click(self, **event_args):
    """Navigate to start inspection"""
    open_form('StartInspectionForm')

  @handle("dashboard_button", "click")
  def dashboard_button_click(self, **event_args):
    """Navigate to dashboard"""
    open_form('LeadershipDashboard')

  @handle("logout_button", "click")
  def logout_button_click(self, **event_args):
    """Logout and return to home"""
    anvil.users.logout()
    open_form('HomeForm')