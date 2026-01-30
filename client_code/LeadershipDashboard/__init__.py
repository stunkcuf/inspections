from ._anvil_designer import LeadershipDashboardTemplate
from anvil import *
import anvil.server
import anvil.tables as tables
from anvil.tables import app_tables

class LeadershipDashboard(LeadershipDashboardTemplate):
  def __init__(self, **properties):
    self.init_components(**properties)

    # Setup facility filter
    facilities = app_tables.facilities.search()
    self.facility_filter.items = [('All Facilities', None)] + [(f['name'], f) for f in facilities]
    self.facility_filter.selected_value = None

    # Setup status filter
    self.status_filter.items = [
      ('All Items', None),
      ('Urgent Only', 'urgent'),
      ('Needs Attention', 'needs_attention'),
      ('Good', 'good')
    ]
    self.status_filter.selected_value = None

    # Load data
    self.load_data()

  def load_data(self):
    """Load inspections and issues"""
    # Get completed inspections
    inspections = list(app_tables.inspections.search(completed=True))

    # Filter by facility if selected
    facility_filter = self.facility_filter.selected_value
    if facility_filter:
      inspections = [i for i in inspections if i['facility'] == facility_filter]

      # Set inspections repeating panel
    self.inspections_repeating.items = inspections

    # Get items needing attention
    all_items = list(app_tables.inspection_items.search())

    # Filter by facility
    if facility_filter:
      all_items = [i for i in all_items if i['inspection']['facility'] == facility_filter]

      # Filter by status
    status_filter = self.status_filter.selected_value
    if status_filter:
      all_items = [i for i in all_items if i['status'] == status_filter]
    else:
      # By default, show urgent and needs_attention only
      all_items = [i for i in all_items if i['status'] in ['urgent', 'needs_attention']]

      # Set issues repeating panel
    self.issues_repeating.items = all_items

  def refresh_button_click(self, **event_args):
    """Refresh data when button clicked"""
    self.load_data()