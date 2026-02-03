from ._anvil_designer import LeadershipDashboardTemplate
from anvil import *
import anvil.users
import anvil.server
import anvil.tables as tables
from anvil.tables import app_tables

class LeadershipDashboard(LeadershipDashboardTemplate):
  def __init__(self, **properties):
    self.init_components(**properties)

    # Debug - print all component names
    print("Components in LeadershipDashboard:")
    for attr_name in dir(self):
      if not attr_name.startswith('_'):
        attr = getattr(self, attr_name)
        if hasattr(attr, '__class__'):
          print(f"  {attr_name}: {attr.__class__.__name__}")

        # Setup facility filter
    facilities = list(app_tables.facilities.search())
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

      # Filter out deleted records
    valid_inspections = []
    for insp in inspections:
      try:
        _ = insp['facility']['name']
        valid_inspections.append(insp)
      except:
        pass

        # Set inspections repeating panel
    self.inspections_repeating.items = valid_inspections

    # Get items needing attention
    all_items = list(app_tables.inspection_items.search())

    # Filter out items with deleted inspections
    valid_items = []
    for item in all_items:
      try:
        _ = item['inspection']['facility']['name']
        _ = item['template_item']['item_description']
        valid_items.append(item)
      except:
        pass

        # Filter by facility
    if facility_filter:
      valid_items = [i for i in valid_items if i['inspection']['facility'] == facility_filter]

      # Filter by status
    status_filter = self.status_filter.selected_value
    if status_filter:
      valid_items = [i for i in valid_items if i['status'] == status_filter]
    else:
      # By default, show urgent and needs_attention only
      valid_items = [i for i in valid_items if i['status'] in ['urgent', 'needs_attention']]

      # Set issues repeating panel
    self.issues_repeating.items = valid_items

  @handle("refresh_button", "click")
  def refresh_button_click(self, **event_args):
    """Refresh data when button clicked"""
    self.load_data()

  @handle("home_button", "click")
  def home_button_click(self, **event_args):
    """Go to home"""
    open_form('HomeForm')

  @handle("new_inspection_button", "click")
  def new_inspection_button_click(self, **event_args):
    """Go to start inspection"""
    open_form('StartInspectionForm')
    def load_data(self):
      """Load inspections and issues"""
    # Get completed inspections
    inspections = list(app_tables.inspections.search(completed=True))

    # Filter by facility if selected
    facility_filter = self.facility_filter.selected_value
    if facility_filter:
      inspections = [i for i in inspections if i['facility'] == facility_filter]

    # Filter out deleted records
    valid_inspections = []
    for insp in inspections:
      try:
        _ = insp['facility']['name']
        valid_inspections.append(insp)
      except:
        pass

    # Set inspections repeating panel
    self.inspections_repeating.items = valid_inspections

    print(f"Loaded {len(valid_inspections)} inspections")

    # Get items needing attention - EXCLUDE RESOLVED ITEMS
    all_items = list(app_tables.inspection_items.search())

    # Filter out items with deleted inspections AND resolved items
    valid_items = []
    for item in all_items:
      try:
        # Test if the linked records still exist
        _ = item['inspection']['facility']['name']
        _ = item['template_item']['item_description']

        # Skip resolved items
        if item.get('resolved'):
          continue

        valid_items.append(item)
      except:
        # Skip items with deleted parent records
        pass

    # Filter by facility
    if facility_filter:
      valid_items = [i for i in valid_items if i['inspection']['facility'] == facility_filter]

    # Filter by status
    status_filter = self.status_filter.selected_value
    if status_filter:
      valid_items = [i for i in valid_items if i['status'] == status_filter]
    else:
      # By default, show urgent and needs_attention only
      valid_items = [i for i in valid_items if i['status'] in ['urgent', 'needs_attention']]

    # Set issues repeating panel
    self.issues_repeating.items = valid_items

    print(f"Loaded {len(valid_items)} unresolved issues")