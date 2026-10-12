"""Replace the floating shoulder bridge with a yoke seated on the cuirass rim."""
def refine_white_yoke():
    # User rejected the replacement metal bridge as well as the floating flap.
    # This joint remains flexible: the existing dark fitted underlayer is shown.
    remove('knight',lambda o:any(s in o.name for s in ['forged clavicle bridge','clavicle bridge fine border','seated collarbone yoke','seated yoke narrow rim','pauldron raised upper ridge','shoulder ridge gilt piping']))
    sc['white_seated_yoke']=2
