from ._anvil_designer import LeadershipDashboardTemplate
from anvil import *
import anvil.users
import anvil.server
import anvil.tables as tables
from anvil.tables import app_tables

class LeadershipDashboard(LeadershipDashboardTemplate):
  def __init__(self, **properties):
    self.init_components(**properties)

    # Facility filter
    facilities = list(app_tables.facilities.search())
    self.facility_filter.items = [('All Facilities', None)] + [(f['name'], f) for f in facilities]
    self.facility_filter.selected_value = None

    # Status filter
    self.status_filter.items = [
      ('All Items', None),
      ('Urgent Only', 'urgent'),
      ('Needs Attention', 'needs_attention'),
      ('Good', 'good')
    ]
    self.status_filter.selected_value = None

    # Show "Assign Task" button only to admins
    current_user = anvil.users.get_user()
    if current_user and current_user['role'] == 'admin':
      self.assign_button.visible = True  # Make sure you have this button in the designer

    self.load_data()

  def load_data(self):
    inspections = list(app_tables.inspections.search(completed=True))
    if self.facility_filter.selected_value:
      inspections = [i for i in inspections if i['facility'] == self.facility_filter.selected_value]

    valid_inspections = [i for i in inspections if i['facility'] is not None]
    self.inspections_repeating.items = valid_inspections

    all_items = list(app_tables.inspection_items.search())
    valid_items = [item for item in all_items 
                   if item['inspection'] and item['inspection']['facility'] 
                   and item['template_item'] and not item['resolved']]

    if self.facility_filter.selected_value:
      valid_items = [i for i in valid_items if i['inspection']['facility'] == self.facility_filter.selected_value]

    status_filter = self.status_filter.selected_value
    if status_filter:
      valid_items = [i for i in valid_items if i['status'] == status_filter]
    else:
      valid_items = [i for i in valid_items if i['status'] in ['urgent', 'needs_attention']]

    self.issues_repeating.items = valid_items

  def refresh_button_click(self, **event_args):
    self.load_data()

  def home_button_click(self, **event_args):
    open_form('HomeForm')

  def new_inspection_button_click(self, **event_args):
    open_form('StartInspectionForm')

  def assign_button_click(self, **event_args):
    open_form('AssignInspectionForm')