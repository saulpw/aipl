from aipl import AIPL, Error
from aipl.interpreter import defop


def test_row_error_does_not_break_pipeline():
    aipl = AIPL()  # not debug/test, so per-row exceptions become Error values
    t = aipl.run_test('!split\n!format\n{nosuchcol}\n!format\nx{_}', 'a b')
    errors = t.rows[0]['_3'].values
    assert len(errors) == 2
    assert all(isinstance(e, Error) for e in errors)
    assert t.rows[0]['_4'].values == ["xAIPL Error (line 3 !format): 'nosuchcol'"]*2


def test_row_error_keeps_cost():
    @defop('test-costly-failure', 0, 0)
    def op_test_costly_failure(aipl, s):
        aipl.cost_usd += 0.5
        raise ValueError(s)

    aipl = AIPL()
    t = aipl.run_test('!split\n!test-costly-failure', 'a b')
    rows = t.rows[0]['_2'].rows
    assert [r['_costs'].rows[0]['usd'] for r in rows] == [0.5, 0.5]
    assert aipl.cost_usd == 0
