from ._anvil_designer import LeadershipDashboardTemplate
from anvil import *
import anvil.media
import anvil.server


class LeadershipDashboard(LeadershipDashboardTemplate):
  PAGE_SIZE = 8

  def __init__(self, **properties):
    self.init_components(**properties)
    self.data = None
    self.status_filter.items = [
      ('Open findings', None), ('Urgent', 'urgent'),
      ('Needs attention', 'needs_attention'), ('Good', 'good')
    ]
    self.status_filter.selected_value = None
    self.finding_limit = self.inspection_limit = self.PAGE_SIZE
    self.inspections_repeating.set_event_handler('x-record-changed', self.refresh)
    self.issues_repeating.set_event_handler('x-record-changed', self.refresh)

  def form_show(self, **event_args):
    if self.data is None:
      self.refresh()

  @handle('refresh_button', 'click')
  def refresh(self, **event_args):
    previous = self.facility_filter.selected_value
    self.loading_label.text = 'Loading inspections…'
    self.loading_label.visible = True
    self.refresh_button.enabled = False
    try:
      self.data = anvil.server.call('dashboard_data')
      self.facility_filter.items = [('All facilities', None)] + self.data['facilities']
      self.facility_filter.selected_value = previous
      self.assign_button.visible = self.data['admin']
      self.loading_label.visible = False
      self.render()
    except Exception:
      self.loading_label.text = 'Could not load the dashboard. Select Refresh to try again.'
    finally:
      self.refresh_button.enabled = True

  @handle('facility_filter', 'change')
  def facility_changed(self, **event_args):
    self.filters_changed()

  @handle('status_filter', 'change')
  def status_changed(self, **event_args):
    self.filters_changed()

  def filters_changed(self):
    self.finding_limit = self.inspection_limit = self.PAGE_SIZE
    self.render()

  def render(self):
    if self.data is None:
      return
    facility = self.facility_filter.selected_value
    status = self.status_filter.selected_value
    inspections = [row for row in self.data['inspections'] if not facility or row['facility_id'] == facility]
    statuses = (status,) if status else ('urgent', 'needs_attention')
    findings = [row for row in self.data['findings']
                if row['status'] in statuses and (not facility or row['facility_id'] == facility)]
    self.inspections_repeating.items = inspections[:self.inspection_limit]
    self.issues_repeating.items = findings[:self.finding_limit]
    self.inspection_count.text = f'{len(inspections)} completed' if inspections else 'No completed inspections.'
    self.finding_count.text = f'{len(findings)} matching results' if findings else 'No findings match these filters.'
    self.more_inspections.visible = len(inspections) > self.inspection_limit
    self.more_findings.visible = len(findings) > self.finding_limit

  @handle('more_inspections', 'click')
  def show_more_inspections(self, **event_args):
    self.inspection_limit += self.PAGE_SIZE
    self.render()

  @handle('more_findings', 'click')
  def show_more_findings(self, **event_args):
    self.finding_limit += self.PAGE_SIZE
    self.render()

  @handle('home_button', 'click')
  def home_button_click(self, **event_args):
    open_form('HomeForm')

  @handle('new_inspection_button', 'click')
  def new_inspection_button_click(self, **event_args):
    open_form('StartInspectionForm')

  @handle('assign_button', 'click')
  def assign_button_click(self, **event_args):
    open_form('HomeForm.AssignInspectionForm')

  @handle('export_button', 'click')
  def export_button_click(self, **event_args):
    try:
      facility_id = self.facility_filter.selected_value
      anvil.media.download(anvil.server.call('export_inspections_csv', facility_id=facility_id))
    except Exception as error:
      alert(str(error), title='Unable to export inspections')
