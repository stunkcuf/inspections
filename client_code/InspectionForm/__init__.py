from ._anvil_designer import InspectionFormTemplate
from anvil import *
import anvil.users
import anvil.server
import anvil.tables as tables
from anvil.tables import app_tables

class InspectionForm(InspectionFormTemplate):
  def __init__(self, inspection, **properties):
    self.init_components(**properties)
    self.inspection = inspection

    # Display facility and inspection type
    self.facility_label.text = f"Facility: {inspection['facility']['name']}"
    self.inspection_type_label.text = f"Inspection Type: {inspection['inspection_type'].replace('_', ' ').title()}"

    # Load checklist items
    self.load_checklist()

  def load_checklist(self):
    """Load checklist items based on inspection type"""
    # Get template items for this inspection type
    templates = app_tables.inspection_templates.search(
      inspection_type=self.inspection['inspection_type']
    )

    # Group by category
    categories = {}
    for template in templates:
      category = template['category']
      if category not in categories:
        categories[category] = []
      categories[category].append(template)

    # Sort items within each category by order
    for category in categories:
      categories[category].sort(key=lambda x: x['order'])

    # Build the checklist UI
    for category_name, items in sorted(categories.items()):
      # Add category header
      category_label = Label(
        text=category_name.replace('_', ' ').title(),
        bold=True,
        font_size=16,
        spacing_above="medium",
        role="checklist-category"
      )
      self.checklist_panel.add_component(category_label)

      # Add each checklist item
      for template in items:
        item_row = self.create_checklist_item(template)
        self.checklist_panel.add_component(item_row)

  def create_checklist_item(self, template):
    """Create a single checklist item row"""
    # Create a flow panel to hold the item
    item_panel = FlowPanel(spacing_above="small", spacing_below="small")

    # Item description
    description = Label(
      text=template['item_description'],
      width=400
    )

    # Status dropdown
    status_dropdown = DropDown(
      items=[
        ('Select Status', None),
        ('✅ Good', 'good'),
        ('⚠️ Needs Attention', 'needs_attention'),
        ('🚨 Urgent', 'urgent')
      ],
      width=150,
      spacing_above="none",
      spacing_below="none"
    )

    # Notes textbox
    notes_box = TextBox(
      placeholder="Add notes...",
      width=200,
      spacing_above="none",
      spacing_below="none"
    )

    # Photo upload
    photo_upload = FileLoader(
      text="📷 Upload Photo",
      width=120,
      spacing_above="none",
      spacing_below="none"
    )

    # Store template reference in the components
    status_dropdown.tag = template
    notes_box.tag = template
    photo_upload.tag = template

    # Add components to row
    item_panel.add_component(description)
    item_panel.add_component(status_dropdown)
    item_panel.add_component(notes_box)
    item_panel.add_component(photo_upload)

    return item_panel

  def submit_button_click(self, **event_args):
    """Save inspection and mark as complete"""

    # Collect all the checklist responses
    saved_count = 0

    for component in self.checklist_panel.get_components():
      if isinstance(component, FlowPanel):
        # Find the dropdown, notes, and photo in this row
        status_dropdown = None
        notes_box = None
        photo_upload = None

        for child in component.get_components():
          if isinstance(child, DropDown) and hasattr(child, 'tag'):
            status_dropdown = child
          elif isinstance(child, TextBox) and hasattr(child, 'tag'):
            notes_box = child
          elif isinstance(child, FileLoader) and hasattr(child, 'tag'):
            photo_upload = child

        # Only save if status was selected
        if status_dropdown and status_dropdown.selected_value:
          template = status_dropdown.tag

          # Get photo if uploaded
          photo = photo_upload.file if photo_upload.file else None

          # Create inspection item record
          app_tables.inspection_items.add_row(
            inspection=self.inspection,
            template_item=template,
            status=status_dropdown.selected_value,
            notes=notes_box.text or "",
            photo=photo
          )
          saved_count += 1

    # Mark inspection as complete
    self.inspection['completed'] = True

    # Show confirmation
    alert(f"Inspection saved! {saved_count} items recorded.")

    # Go back to start form
    open_form('StartInspectionForm')

  def back_button_click(self, **event_args):
    """Go back to start inspection"""
    open_form('StartInspectionForm')

  def home_button_click(self, **event_args):
    """Go to home"""
    open_form('HomeForm')

  def cancel_button_click(self, **event_args):
    """Cancel inspection and go back"""
    # Ask for confirmation
    if confirm("Are you sure you want to cancel this inspection? Any progress will be lost."):
      # Delete the incomplete inspection record
      self.inspection.delete()

      # Go back to start inspection form
      open_form('StartInspectionForm')