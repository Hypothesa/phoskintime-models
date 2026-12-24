"""Fitted PhosKinTime models tied to ChronosPTM data, and `pktmodels.Study`: one study folder, raw files to a model."""
__version__ = "0.2.0"
__all__ = ["Study", "View"]


def __getattr__(name):
    # `Study` and `View` are imported on first use, so `import pktmodels` and the command line stay as light as before.
    if name == "Study":
        from pktmodels.facade import Study
        return Study
    if name == "View":
        from pktmodels.view import View
        return View
    raise AttributeError(f"module 'pktmodels' has no attribute {name!r}")
