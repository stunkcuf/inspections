from ._anvil_designer import Form1Template
from anvil import *
import anvil.server

class Form1(Form1Template):
  def __init__(self, **properties):
    self.init_components(**properties)

  @handle("button_1", "click")
  def button_1_click(self, **event_args):
    """Populate Facilities"""
    result = anvil.server.call('populate_facilities')
    alert(result)

  @handle("button_2", "click")
  def button_2_click(self, **event_args):
    """Populate Users"""
    result = anvil.server.call('populate_users')
    alert(result)

  @handle("button_3", "click")
  def button_3_click(self, **event_args):
    """Populate Weekly Templates"""
    result = anvil.server.call('populate_templates_weekly')
    alert(result)

  @handle("button_4", "click")
  def button_4_click(self, **event_args):
    """Populate Monthly Templates"""
    result = anvil.server.call('populate_templates_monthly')
    alert(result)

  @handle("button_5", "click")
  def button_5_click(self, **event_args):
    """Populate Seasonal Templates"""
    result = anvil.server.call('populate_templates_seasonal')
    alert(result)