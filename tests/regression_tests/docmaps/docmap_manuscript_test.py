import os
import pytest
import requests
import json

DEFAULT_DATA_HUB_API_REGRESSION_TEST_URL_PREFIX = 'http://localhost:8000'
DATA_HUB_API_REGRESSION_TEST_URL_PREFIX_ENV = 'DATA_HUB_API_REGRESSION_TEST_URL_PREFIX'

DOCMAP_BY_MANUSCRIPT_PATH = (
    '/enhanced-preprints/docmaps/v2/by-publisher/elife/get-by-manuscript-id'
)
MANUSCRIPT_ID_LIST = [
    '85111',  # first DocMap
    '86628',  # bioRxiv preprint server
    '89891',  # medRxiv preprint server
    '86873',  # arXiv preprint server
    '87193',  # OSF preprint server
    '87198',  # Research Square preprint server and have related article
    # for 88984 hypothesis annotation links to v10 but we decided to use v11 for production process
    # and it is also inside a collection:
    '88984',
    '91729',  # have related article
    '86824',  # have related podcast
    # have both related article and podcast, has VoR after the first version, one of the six:
    '80984',  # And also has VoRs updates (has two versions)
    '88266',  # have both related article and collection
    '84553',  # Opt-Ins, have VoR after first version
    '85596',  # Opt-Ins, have collections, have VoR after second version
    '87356',  # Has VoRs updates (has three versions)
    '95285',  # Has Authorea preprint (manual hypothesis matching)
    '104779',  # OSF preprint with version included in URL from hypothesis
    '85646',  # Opt-Ins, have VOR after second version
    '109042',  # Has Figshare preprint (manual hypothesis matching with irregular_preprint_url)
    '108175',  # Has SSRN preprint (manual hypothesis matching with irregular_preprint_url)
    '108495',  # OSF preprint with version included in URL
    # have Author Response with different creation version
    '110004',  # new bioRxiv preprint server prefix with evaluations
    '110458',  # new medRxiv preprint server prefix
    '90679',  # Has deleted annotations
    '109426',  # Has changes MSA
    '100097',  # Has joint, individual, and editor-assessed note (joint in v1, editor-assessed note in v3)
]


@pytest.fixture(name='regression_test_url_prefix')
def _regression_test_url_prefix() -> str:
    return os.getenv(
        DATA_HUB_API_REGRESSION_TEST_URL_PREFIX_ENV,
        DEFAULT_DATA_HUB_API_REGRESSION_TEST_URL_PREFIX
    )


@pytest.fixture(name='regression_test_docmap_by_manuscript_url')
def _regression_test_docmap_by_manuscript_url(
    regression_test_url_prefix: str
) -> str:
    return regression_test_url_prefix + DOCMAP_BY_MANUSCRIPT_PATH


@pytest.mark.parametrize('manuscript_id', MANUSCRIPT_ID_LIST)
def test_should_match_example_response(
    regression_test_docmap_by_manuscript_url: str,
    manuscript_id: str
):
    response = requests.get(
        url=regression_test_docmap_by_manuscript_url,
        params={'manuscript_id': manuscript_id}
    )
    response.raise_for_status()
    with open(
        f'data/docmaps/regression_test/docmap_by_manuscript_id/{manuscript_id}.json',
        'r'
    ) as file:
        example_response = json.load(file)
    assert response.json() == example_response
