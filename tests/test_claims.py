from groundcheck.claims import extract_claims


def test_condition_preserved():
    text = 'Customers may return items if unopened and unused.'
    assert extract_claims(text) == [text]


def test_shared_subject():
    assert extract_claims('The plan costs $20 and includes storage.') == ['The plan costs $20', 'The plan includes storage.']


def test_explicit_subjects():
    assert extract_claims('Alice is eligible and Bob is enrolled.') == ['Alice is eligible', 'Bob is enrolled.']


def test_temporal_scope_preserved():
    text = 'The plan costs $20 and includes storage until June.'
    assert extract_claims(text) == [text]
