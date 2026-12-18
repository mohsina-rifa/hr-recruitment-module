"""Regression: the image runs Python 3.13, which evaluates annotations when the class is built.

A `cv.CheckedCv` annotation inside the serializer resolved `cv` to the serializer's own file
field instead of the module, so the app failed to start in Docker while 3.14 tests passed.
"""

import inspect

from applications.cv import CheckedCv
from applications.serializers import ApplySerializer


def test_the_apply_serializer_annotations_resolve_as_python_3_13_evaluates_them():
    hints = inspect.get_annotations(ApplySerializer.validate_cv, eval_str=True)

    assert hints["return"] is CheckedCv
