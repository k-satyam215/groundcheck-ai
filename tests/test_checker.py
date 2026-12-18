import pytest

from groundcheck import check_grounding


@pytest.mark.parametrize('reference,answer,expected', [
    ('The plan costs $20.', 'The plan costs $20.', 'SUPPORTED'),
    ('The plan costs $20.', 'The plan includes insurance.', 'UNSUPPORTED'),
    ('Alice earns $50. Bob earns $70.', 'Alice earns $70.', 'CONTRADICTED'),
    ('The fee is $20.', 'The fee is €20.', 'UNSUPPORTED'),
    ('The fee is $20.', 'The refund is $20.', 'UNSUPPORTED'),
    ('Refunds are not allowed.', 'Refunds are allowed.', 'CONTRADICTED'),
    ('Customers may cancel.', 'Customers can cancel.', 'SUPPORTED'),
    ('Customers may cancel.', 'Customers must cancel.', 'UNSUPPORTED'),
    ('Refunds are allowed only if unopened.', 'Refunds are allowed.', 'UNSUPPORTED'),
    ('Refunds are allowed except for digital goods.', 'Refunds are allowed.', 'UNSUPPORTED'),
    ('The fee is $20. The fee is $30.', 'The fee is $20.', 'UNSUPPORTED'),
    ('The warranty lasts 2 weeks.', 'The warranty lasts 14 days.', 'SUPPORTED'),
    ('Returns are allowed within 30 days.', 'Returns are allowed within 28 days.', 'UNSUPPORTED'),
    ('The return window is 30 days.', 'The return window is 28 days.', 'CONTRADICTED'),
    ('The plan costs $20.', 'Mars has moons.', 'OFF_TOPIC'),
    ('', 'Mars has moons.', 'UNSUPPORTED'),
    ('Alice trusts Bob.', 'Bob trusts Alice.', 'UNSUPPORTED'),
    ('The discount is 20 percent.', 'The discount is 20%.', 'SUPPORTED'),
    ('The fee is $1,000.', 'The fee is $1000.', 'SUPPORTED'),
    ('The plan includes dental care.', 'The plan includes comprehensive oral treatment.', 'UNSUPPORTED'),
])
def test_verdict(reference, answer, expected):
    assert check_grounding(reference, answer).claims[0].verdict == expected


def test_mixed_and_required():
    result = check_grounding('The plan costs $20.', 'The plan costs $20 and includes insurance.', ['The plan costs $20.', 'The plan includes insurance.'])
    assert result.grounding_score == 50
    assert result.missing_required_facts == ['The plan includes insurance.']


def test_empty():
    assert check_grounding('', '').grounding_score is None


@pytest.mark.parametrize('reference,answer', [
    ('The plan includes 2 devices.', 'The plan includes 3 devices.'),
    ('The fee is at least $20.', 'The fee is $20.'),
    ('The fee is $20 per month.', 'The fee is $20 per year.'),
    ('Alice is eligible.', 'Bob is eligible.'),
])
def test_abstain_on_ambiguous_or_misaligned_facts(reference, answer):
    assert check_grounding(reference, answer).claims[0].verdict == 'UNSUPPORTED'


@pytest.mark.parametrize('reference,answer', [
    ('Alice earns $20.', 'Bob earns $20.'),
    ('Alice supervises Bob.', 'Bob supervises Alice.'),
    ('The machine can lift 20 kg.', 'The machine may lift 20 kg.'),
    ('The fee is approximately $20.', 'The fee is $20.'),
    ('The fee is ~ $20.', 'The fee is $20.'),
    ('The fee is > $20.', 'The fee is < $20.'),
    ('The fee is 20 kg.', 'The fee is 20 g.'),
    ('The plan costs $20 and includes storage for members.', 'The plan costs $20.'),
    ('Refunds are not not allowed.', 'Refunds are not allowed.'),
    ('The fee is $20. The fee is $30.', 'The fee is $30.'),
])
def test_adversarial_no_false_support(reference, answer):
    assert all(row.verdict == 'UNSUPPORTED' for row in check_grounding(reference, answer).claims)
