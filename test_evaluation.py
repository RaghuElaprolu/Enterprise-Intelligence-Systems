from sap_agent.evaluation import canonical
def test_canonical_ignores_row_order():
    a=[{"id":1},{"id":2}]
    b=[{"id":2},{"id":1}]
    assert canonical(a)==canonical(b)
