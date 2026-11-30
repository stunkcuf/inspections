from ._anvil_designer import InspectionFormTemplate
from anvil import *
import anvil.server
import anvil.js


class InspectionForm(InspectionFormTemplate):
  def __init__(self, inspection, assignment=None, **properties):
    self.init_components(**properties)
    self.inspection = inspection
    self.post_rain = inspection['inspection_type'] == 'post_rain'
    self.current_page = 0
    self.controls = {}
    self.responses = {}
    self.busy = False
    try:
      data = anvil.server.call('load_inspection_draft', inspection)
    except Exception as error:
      alert(str(error), title='Unable to load inspection')
      open_form('HomeForm')
      return

    self.inspection_type_label.text = (
      'Post-Rain Building Inspection' if self.post_rain
      else dict((key, label) for label, key in anvil.server.call('inspection_type_options')).get(
        inspection['inspection_type'], inspection['inspection_type'].replace('_', ' ').title()
      )
    )
    details = [inspection['facility']['name'], inspection['building'], data['inspector']]
    if inspection['inspection_date']:
      details.append(inspection['inspection_date'].strftime('%b %d, %Y'))
    self.facility_label.text = '  ·  '.join(value for value in details if value)
    self.guidance = data['guidance']
    self.guidance_button.visible = bool(self.guidance)
    self.escalation_label.visible = self.post_rain

    categories = {}
    for template in sorted(data['templates'], key=lambda row: row['order'] or 0):
      categories.setdefault(template['category'], []).append(template)
    self.categories = list(categories.items()) if self.post_rain else sorted(categories.items())
    for row in data['items']:
      if row['template_item']:
        self.responses[row['template_item'].get_id()] = {
          name: row[name] for name in ('status', 'notes', 'photo', 'location', 'severity', 'follow_up')
        }
    if not self.categories:
      alert('No checklist items apply to this inspection.')
      open_form('HomeForm')
      return
    if self.responses:
      self.current_page = next(
        (page for page, (_, items) in enumerate(self.categories)
         if any(not self.responses.get(item.get_id(), {}).get('status') for item in items)),
        len(self.categories) - 1
      )
    self.show_page()

  def show_page(self):
    self.checklist_panel.clear()
    self.controls.clear()
    category, items = self.categories[self.current_page]
    self.section_label.text = category if self.post_rain else category.replace('_', ' ').title()
    self.back_button.visible = self.current_page > 0
    last_page = self.current_page == len(self.categories) - 1
    self.submit_button.text = 'Submit inspection' if last_page else 'Next section'
    for template in items:
      self.checklist_panel.add_component(self.item_card(template))
    self.update_progress()

  def update_progress(self, **event_args):
    total = sum(len(items) for _, items in self.categories)
    checked = sum(
      bool(self.controls[key]['status'].selected_value if key in self.controls
           else self.responses.get(key, {}).get('status'))
      for _, items in self.categories for key in [row.get_id() for row in items]
    )
    self.progress_label.text = (
      f'Section {self.current_page + 1} of {len(self.categories)}  ·  {checked} of {total} checked'
    )

  def item_card(self, template):
    key = template.get_id()
    saved = self.responses.get(key, {})
    card = ColumnPanel(role='inspection-item')
    card.add_component(Label(text=template['item_description'], role='inspection-item-title'))
    options = [('Choose a result', None), ('OK' if self.post_rain else 'Good', 'good'),
               ('Needs attention', 'needs_attention'), ('Urgent', 'urgent')]
    if self.post_rain:
      options.append(('Not applicable', 'not_applicable'))
    status = DropDown(items=options, selected_value=saved.get('status'))
    card.add_component(Label(text='Result', role='inspection-meta'))
    card.add_component(status)
    notes = TextArea(placeholder='Notes (optional)', text=saved.get('notes') or '', height=64)
    card.add_component(notes)
    details = ColumnPanel()
    controls = {'status': status, 'notes': notes}
    if self.post_rain:
      controls.update(
        location=TextBox(placeholder='Exact location', text=saved.get('location') or ''),
        severity=DropDown(items=[('Select severity', None)] + [(s, s) for s in ('Minor', 'Moderate', 'Severe')],
                          selected_value=saved.get('severity')),
        follow_up=TextBox(placeholder='Work order number or follow-up (optional)', text=saved.get('follow_up') or '')
      )
      for name, title in [('location', 'Exact location'), ('severity', 'Severity'),
                          ('follow_up', 'Work order or follow-up (optional)')]:
        details.add_component(Label(text=title, role='inspection-meta'))
        details.add_component(controls[name])
      details.add_component(Label(text='Photo required for deficiencies.', role='inspection-meta'))
    photo = FileLoader(text='Replace photo' if saved.get('photo') else 'Attach photo',
                       file_types='image/*', role='inspection-secondary')
    controls['photo'] = photo
    if saved.get('photo'):
      details.add_component(Label(text='Photo attached', role='inspection-meta'))
    details.add_component(photo)
    card.add_component(details)
    self.controls[key] = controls

    def status_changed(**event_args):
      details.visible = not self.post_rain or status.selected_value in ('needs_attention', 'urgent')
      self.update_progress()

    status.set_event_handler('change', status_changed)
    details.visible = not self.post_rain or status.selected_value in ('needs_attention', 'urgent')
    return card

  def page_responses(self):
    responses = {}
    for key, fields in self.controls.items():
      response = {}
      for name, component in fields.items():
        if name == 'photo':
          response[name] = component.file or self.responses.get(key, {}).get(name)
        elif name in ('status', 'severity'):
          response[name] = component.selected_value
        else:
          response[name] = component.text
      responses[key] = response
    return responses

  def save_page(self, complete=False):
    if self.busy:
      return False
    self.set_busy(True)
    try:
      responses = self.page_responses()
      count = anvil.server.call('save_inspection_draft', self.inspection, responses, complete)
      self.responses.update(responses)
    except Exception as error:
      alert(str(error), title='Unable to save inspection')
      return False
    finally:
      self.set_busy(False)
    if complete:
      Notification(f'Inspection submitted. {count} results recorded.', style='success').show()
      open_form('HomeForm')
    return True

  def set_busy(self, busy):
    self.busy = busy
    for button in (self.back_button, self.submit_button, self.home_button, self.cancel_button):
      button.enabled = not busy

  def move_to(self, page):
    self.current_page = page
    self.show_page()
    anvil.js.window.scrollTo(0, 0)

  @handle('submit_button', 'click')
  def submit_button_click(self, **event_args):
    last_page = self.current_page == len(self.categories) - 1
    if last_page:
      if self.save_page() and (not self.post_rain or self.review_post_rain()):
        self.save_page(complete=True)
    elif self.save_page():
      self.move_to(self.current_page + 1)

  def review_post_rain(self):
    for page, (_, items) in enumerate(self.categories):
      for item in items:
        values = self.responses.get(item.get_id(), {})
        if not values.get('status'):
          message = 'Choose a result for this item.'
        elif values['status'] in ('needs_attention', 'urgent') and not (
          (values.get('location') or '').strip() and values.get('severity') and values.get('photo')
        ):
          message = 'Add the exact location, severity, and a photo.'
        else:
          continue
        self.move_to(page)
        alert(f"{item['item_description']}\n\n{message}", title='Checklist needs review')
        return False
    return True

  @handle('back_button', 'click')
  def back_button_click(self, **event_args):
    if self.current_page > 0 and self.save_page():
      self.move_to(self.current_page - 1)

  @handle('guidance_button', 'click')
  def guidance_button_click(self, **event_args):
    alert(self.guidance, title='Post-rain inspection guidance', large=True)

  @handle('home_button', 'click')
  def home_button_click(self, **event_args):
    if self.save_page():
      Notification('Draft saved. Resume it from Home.', style='success').show()
      open_form('HomeForm')

  @handle('cancel_button', 'click')
  def cancel_button_click(self, **event_args):
    if self.busy or not confirm('Discard this draft and its saved results?', title='Discard draft'):
      return
    self.set_busy(True)
    try:
      anvil.server.call('discard_inspection_draft', self.inspection)
    except Exception as error:
      alert(str(error), title='Unable to discard draft')
      return
    finally:
      self.set_busy(False)
    open_form('HomeForm')
