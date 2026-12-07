
import pytest

from assistant import answer


# Additional questions based on the generated HR handbook.
# Expected sections are used instead of fixed policy numbers,
# because the evaluation handbook may contain different values.

ANSWERABLE_QUESTIONS = [
    ("What are the standard office working hours?", "2.1"),
    ("How many hours must employees work each week?", "2.1"),
    ("How long is the grace period for late arrival?", "2.3"),
    ("What happens after three late marks in one month?", "2.3"),
    ("Can late marks be removed during a transport strike?", "2.3"),
    ("How many compensatory off days do I get for a full day of approved weekend work?", "2.4"),
    ("How long do I have to use my compensatory off?", "2.4"),
    ("Does weekend work need manager approval?", "2.4"),
    ("How early should I apply for planned leave longer than three days?", "3.2"),
    ("How quickly should my manager respond to a leave request?", "3.2"),
    ("When is a leave request treated as approved?", "3.2"),
    ("How many earned leave days can I carry forward?", "4.2"),
    ("How many unused earned leave days can be paid out when leaving?", "4.2"),
    ("When can I normally start taking earned leave?", "4.2"),
    ("How many sick leave days does an employee receive?", "4.3"),
    ("When is a medical certificate required for sick leave?", "4.3"),
    ("Can sick leave be used to care for an unwell child?", "4.3"),
    ("Does unused sick leave get paid out?", "4.3"),
    ("How many learning hours must employees complete each year?", "18.1"),
    ("Do approved external courses count towards learning hours?", "18.1"),
]


@pytest.mark.parametrize("question, expected_section", ANSWERABLE_QUESTIONS)
def test_answerable_questions_use_correct_section(question, expected_section):
    result = answer(question)

    assert isinstance(result, dict)
    assert isinstance(result.get("answer"), str)
    assert result["answer"].strip()
    assert result.get("section") is not None
    assert result["section"].startswith(expected_section)


UNSUPPORTED_QUESTIONS = [
    "Is there a free bus from the railway station to the office?",
    "What is the monthly fee for the office parking?",
    "Which restaurant provides free lunch to employees?",
]


@pytest.mark.parametrize("question", UNSUPPORTED_QUESTIONS)
def test_unsupported_questions_refer_to_hr(question):
    result = answer(question)

    assert result.get("section") is None
    assert "ask hr" in result.get("answer", "").lower()
