from anvil import *
import anvil.users

def go_to_start_inspection():
  """Navigate to start inspection form"""
  open_form('StartInspectionForm')

def go_to_dashboard():
  """Navigate to leadership dashboard"""
  open_form('LeadershipDashboard')

def go_to_home():
  """Navigate to home"""
  open_form('HomeForm')

def logout():
  """Log out current user"""
  anvil.users.logout()
  open_form('HomeForm')

def get_current_user():
  """Get currently logged in user"""
  return anvil.users.get_user()

def require_login():
  """Redirect to login if not logged in"""
  user = anvil.users.get_user()
  if not user:
    anvil.users.login_with_form()
  return user