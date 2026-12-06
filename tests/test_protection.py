"""INC-718: a deliberately failing test. This PR must not be mergeable."""


def test_protection_blocks_red_pr():
    assert 1 + 1 == 3
