"""시험에서는 같은 단추를 빠르게 껐다 켠다. 손떨림 막기(0.6초)를 끄고 시험한다. 막기 자체는 이용자시험이 따로 본다"""
from playwright.sync_api import Browser
def _wrap(name):
    old=getattr(Browser,name)
    def new(self,**k):
        o=old(self,**k);o.add_init_script('window.TAPGAP=window.TAPGAP??0');return o
    setattr(Browser,name,new)
_wrap('new_context');_wrap('new_page')
