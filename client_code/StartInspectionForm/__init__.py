from ._anvil_designer import StartInspectionFormTemplate
from anvil import *
import anvil.server
import anvil.users
from anvil.tables import app_tables
import datetime


class StartInspectionForm(StartInspectionFormTemplate):
  def __init__(self, assignment=None, **properties):
    self.init_components(**properties)
    if not anvil.users.get_user():
      open_form('HomeForm')
      return

    self.assignment = assignment
    facilities = sorted(app_tables.facilities.search(), key=lambda row: (row['name'] or '').lower())
    self.facility_dropdown.items = [('Select a facility', None)] + [(row['name'], row) for row in facilities]
    self.inspection_type_dropdown.items = [('Select an inspection type', None)] + anvil.server.call('inspection_type_options')
    self.facility_dropdown.selected_value = None
    self.inspection_type_dropdown.selected_value = None
    self.date_picker.date = datetime.date.today()

    if assignment:
      self.facility_dropdown.selected_value = assignment['facility']
      self.inspection_type_dropdown.selected_value = assignment['inspection_type']
      self.facility_dropdown.enabled = False
      self.inspection_type_dropdown.enabled = False
      if assignment['completed_inspection']:
        open_form('InspectionForm', inspection=assignment['completed_inspection'])
        return
    self.inspection_type_changed()

  @handle('inspection_type_dropdown', 'change')
  def inspection_type_changed(self, **event_args):
    show_building = self.inspection_type_dropdown.selected_value == 'post_rain'
    self.building_label.visible = show_building
    self.building_input.visible = show_building

  @handle('start_button', 'click')
  def start_button_click(self, **event_args):
    facility = self.facility_dropdown.selected_value
    inspection_type = self.inspection_type_dropdown.selected_value
    if not all((facility, inspection_type, self.date_picker.date)):
      alert('Choose a facility, inspection type, and date.')
      return
    building = (self.building_input.text or '').strip() if inspection_type == 'post_rain' else ''
    if inspection_type == 'post_rain' and not building:
      alert('Enter the building name.')
      self.building_input.focus()
      return
    self.start_button.enabled = False
    try:
      inspection = anvil.server.call(
        'start_inspection_draft', facility, inspection_type, self.date_picker.date, building, self.assignment
      )
    except Exception as error:
      alert(str(error), title='Unable to start inspection')
      return
    finally:
      self.start_button.enabled = True
    open_form('InspectionForm', inspection=inspection)

  @handle('home_button', 'click')
  def home_button_click(self, **event_args):
    open_form('HomeForm')

  @handle('dashboard_button', 'click')
  def dashboard_button_click(self, **event_args):
    open_form('LeadershipDashboard')
