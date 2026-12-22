"""The one place the kit imports phoskintime.

phoskintime 0.7.1 moved its modules into subpackages and kept no aliases for the old paths, so a move changes this
file only. The imports are made when a function is called: importing the library takes seconds.
"""


def api():
    """`phoskintime.networkmodel.run.api` (validate_inputs, problem, run, read_results, simulate, make_bundle, check_bundle)."""
    from phoskintime.networkmodel.run import api as _api
    return _api


def config_text(template: str, settings: dict) -> str:
    """phoskintime 0.7.1's config template with ``key = value`` lines replaced; only `legacy` uses it."""
    from phoskintime.networkmodel.run.example import config_text as _config_text
    return _config_text(template, settings)


def shipped_file(name: str):
    """Path of a file the library ships, such as a priors file (`config_loader.shipped_file`)."""
    from phoskintime.config_loader import shipped_file as _shipped_file
    return _shipped_file(name)


def study():
    """`phoskintime.study` (init, load, check, run). phoskintime 0.7.1 has none: the release that adds it is needed."""
    try:
        from phoskintime import study as _study
    except ImportError:
        raise RuntimeError("the installed phoskintime has no `phoskintime.study` (0.7.1 has none); install the release "
                           "that has study folders") from None
    return _study


def study_mapping():
    """`phoskintime.study.mapping`: how `study map` names entities and which statuses it accepts."""
    from phoskintime.study import mapping
    return mapping


def study_ids():
    """`phoskintime.study.ids`: the canonical ids and PTM names."""
    from phoskintime.study import ids
    return ids


def has_study() -> bool:
    try:
        study()
    except RuntimeError:
        return False
    return True


def kinase_drive():
    """The library's kinase-drive class (`model.kinase_drive.KinaseDrive`), for the drive-shape tests."""
    from phoskintime.networkmodel.model.kinase_drive import KinaseDrive
    return KinaseDrive
