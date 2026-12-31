import math
from qa.narration_pace_gate import validate

def test_natural_and_rejected_old_stretch():
    assert validate(25.575,27.5,[1,.92])
    assert not validate(19.375,28.934,[1,.67])
    assert not validate(25,25,[.74,1.12])
    assert not validate(0,25,[1])
    assert not validate(25,25,[math.nan])
    assert not validate(25,25,[])
