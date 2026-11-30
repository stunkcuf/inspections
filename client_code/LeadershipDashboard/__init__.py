from ._anvil_designer import LeadershipDashboardTemplate
from anvil import *
import anvil.users
import anvil.server
import anvil.media
import anvil.tables as tables
from anvil.tables import app_tables


class LeadershipDashboard(LeadershipDashboardTemplate):
  def __init__(self, **properties):
    self.init_components(**properties)

    if not anvil.users.get_user():
      open_form('HomeForm')
      return
    facilities = list(app_tables.facilities.search())
    self.facility_filter.items = [('All Facilities', None)] + [(f['name'], f) for f in facilities]
    self.facility_filter.selected_value = None

    self.status_filter.items = [
      ('Open findings', None),
      ('Urgent Only', 'urgent'),
      ('Needs Attention', 'needs_attention'),
      ('Good', 'good')
    ]
    self.status_filter.selected_value = None

    current_user = anvil.users.get_user()
    if current_user and current_user['role'] == 'admin':
      self.assign_button.visible = True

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
                   and item['inspection']['completed'] and item['template_item'] and not item['resolved']]

    if self.facility_filter.selected_value:
      valid_items = [i for i in valid_items if i['inspection']['facility'] == self.facility_filter.selected_value]

    status_filter = self.status_filter.selected_value
    if status_filter:
      valid_items = [i for i in valid_items if i['status'] == status_filter]
    else:
      valid_items = [i for i in valid_items if i['status'] in ['urgent', 'needs_attention']]

    self.issues_repeating.items = valid_items

  @handle("refresh_button", "click")
  def refresh_button_click(self, **event_args):
    self.load_data()

  @handle("home_button", "click")
  def home_button_click(self, **event_args):
    open_form('HomeForm')

  @handle("new_inspection_button", "click")
  def new_inspection_button_click(self, **event_args):
    open_form('StartInspectionForm')

  @handle("assign_button", "click")
  def assign_button_click(self, **event_args):
    open_form('HomeForm.AssignInspectionForm')

  @handle('export_button', 'click')
  def export_button_click(self, **event_args):
    try:
      anvil.media.download(anvil.server.call('export_inspections_csv', self.facility_filter.selected_value))
    except Exception as error:
      alert(str(error), title='Unable to export inspections')
