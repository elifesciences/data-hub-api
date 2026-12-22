from unittest.mock import patch

import pytest

from data_hub_api.docmaps.v2.api_input_typing import (
    ApiEvaluationInput,
    ApiManuscriptVersionInput
)
from data_hub_api.docmaps.v2.codecs.elife_manuscript import get_elife_manuscript_version_doi
from data_hub_api.docmaps.v2.codecs import evaluation as evaluation_module
from data_hub_api.docmaps.v2.codecs.evaluation import (
    DOCMAP_EVALUATION_TYPE_FOR_EVALUATION_SUMMARY,
    DOCMAP_EVALUATION_TYPE_FOR_REPLY,
    DOCMAP_EVALUATION_TYPE_FOR_REVIEW_ARTICLE,
    DOI_ROOT_URL,
    HYPOTHESIS_URL,
    REVIEW_AUTHORSHIP_INDIVIDUAL,
    REVIEW_AUTHORSHIP_JOINT,
    SCIETY_ARTICLES_ACTIVITY_URL,
    SCIETY_ARTICLES_EVALUATIONS_URL,
    get_anonymous_reviewer_participant,
    get_docmap_actions_for_evaluations,
    get_docmap_affiliation,
    get_docmap_affiliation_location,
    get_docmap_evaluation_content_url_for_data_hub,
    get_docmap_evaluation_output_content_for_data_hub,
    get_docmap_evaluation_input,
    get_docmap_evaluation_output,
    get_docmap_evaluation_content_list,
    get_docmap_evaluation_output_content,
    get_docmap_evaluation_output_content_url,
    get_docmap_evaluation_participants,
    get_docmap_evaluation_participants_for_evaluation_summary_type,
    get_docmap_evaluation_participants_for_evalution_summary_type,
    get_docmap_evaluation_participants_for_review_article_type,
    get_docmap_evaluation_type_form_tags,
    get_docmap_review_authorship,
    get_first_line_of_annotation_content_without_markdown,
    get_named_reviewer_participant,
    get_elife_evaluation_doi,
    get_elife_evaluation_doi_url,
    get_related_organization_detail,
    get_rp_meca_path_action
)
from data_hub_api.utils.url import get_basepath
from tests.unit_tests.docmaps.v2.test_data import (
    ANNOTATION_CREATED_TIMESTAMP_1,
    ANNOTATION_UPDATED_TIMESTAMP_1,
    DOCMAPS_QUERY_RESULT_EVALUATION_1,
    DOCMAPS_QUERY_RESULT_ITEM_1,
    DOI_1,
    EDITOR_DETAIL_1,
    ELIFE_DOI_1,
    ELIFE_DOI_VERSION_STR_1,
    EVALUATION_SUFFIX_1,
    HYPOTHESIS_ID_1,
    LICENSE_1,
    MANUSCRIPT_VERSION_1,
    MANUSCRIPT_VERSION_2,
    REVIEW_ARTICLE_EVALUATION_1,
    REVIEWER_DETAIL_1,
    REVIEWER_DETAIL_2,
    RP_MECA_PATH_1,
    SENIOR_EDITOR_DETAIL_1
)


class TestGetElifeEvaluationDoi:
    def test_should_return_evaluation_doi_with_suffix_if_defined(self):
        elife_doi = 'elife_doi_1'
        elife_doi_version_str = 'elife_doi_version_str_1'
        evaluation_suffix = 'evaluation_suffix_1'
        actual_result = get_elife_evaluation_doi(
            elife_doi=elife_doi,
            elife_doi_version_str=elife_doi_version_str,
            evaluation_suffix=evaluation_suffix
        )
        assert actual_result == 'elife_doi_1.elife_doi_version_str_1.evaluation_suffix_1'


class TestGetElifeEvaluationDoiUrl:
    def test_should_return_none_if_elife_doi_is_none(self):
        assert not get_elife_evaluation_doi_url(
            elife_evaluation_doi=None,
        )

    def test_should_return_elife_evaluation_doi_url_when_defined(self):
        result = get_elife_evaluation_doi_url(
            elife_evaluation_doi='elife_evaluation_doi_1',
        )
        assert result == f'{DOI_ROOT_URL}elife_evaluation_doi_1'


class TestGetDocmapEvaluationInput:
    def test_should_populate_evaluation_input(self):
        result = get_docmap_evaluation_input(
            query_result_item=DOCMAPS_QUERY_RESULT_ITEM_1,
            manuscript_version=MANUSCRIPT_VERSION_1,
            evaluation_suffix=EVALUATION_SUFFIX_1,
            docmap_evaluation_type='docmap_evaluation_type_1'
        )
        assert result == {
            'type': 'docmap_evaluation_type_1',
            'doi': get_elife_evaluation_doi(
                elife_doi=ELIFE_DOI_1,
                elife_doi_version_str=ELIFE_DOI_VERSION_STR_1,
                evaluation_suffix=EVALUATION_SUFFIX_1
            )
        }


class TestGetDocmapEvaluationOutputContentUrl:
    def test_should_raise_error_if_base_url_not_one_expected(self):
        base_url = 'base_url_1'
        hypothesis_id = 'hypothesis_id_1'
        with pytest.raises(AssertionError):
            get_docmap_evaluation_output_content_url(base_url, hypothesis_id)

    def test_should_populate_the_content_url_correctly_per_given_base_url(self):
        hypothesis_id = 'hypothesis_id_1'
        preprint_doi = 'preprint_doi_1'

        result = get_docmap_evaluation_output_content_url(HYPOTHESIS_URL, hypothesis_id)
        assert result == 'https://hypothes.is/a/hypothesis_id_1'

        result = get_docmap_evaluation_output_content_url(
            SCIETY_ARTICLES_ACTIVITY_URL, hypothesis_id, preprint_doi
        )
        assert result == (
            'https://sciety.org/articles/activity/preprint_doi_1#hypothesis:hypothesis_id_1'
        )
        result = get_docmap_evaluation_output_content_url(
            SCIETY_ARTICLES_EVALUATIONS_URL, hypothesis_id
        )
        assert result == 'https://sciety.org/evaluations/hypothesis:hypothesis_id_1/content'

    def test_should_raise_error_with_activity_url_if_preprint_doi_not_defined(self):
        hypothesis_id = 'hypothesis_id_1'
        with pytest.raises(AssertionError):
            get_docmap_evaluation_output_content_url(
                base_url=SCIETY_ARTICLES_ACTIVITY_URL,
                hypothesis_id=hypothesis_id,
                preprint_doi=None
            )


class TestGetDocmapEvaluationContentUrlForDataHub:
    def test_should_populate_the_content_url_correctly_per_given_base_url(self):
        assert get_docmap_evaluation_content_url_for_data_hub(
            HYPOTHESIS_ID_1
        ) == (
            get_basepath()
            + 'enhanced-preprints/docmaps/v2/evaluation/get-by-evaluation-id?evaluation_id='
            + HYPOTHESIS_ID_1
        )


class TestGetDocmapEvaluationOutputContentForDataHub:
    def test_should_populate_evaluation_output_content_for_data_hub(self):
        assert get_docmap_evaluation_output_content_for_data_hub(HYPOTHESIS_ID_1) == {
            'type': 'web-page',
            'url': get_docmap_evaluation_content_url_for_data_hub(HYPOTHESIS_ID_1)
        }


class TestGetDocmapEvaluationOutputContent:
    def test_should_populate_evaluation_output_content(self):
        hypothesis_id = 'hypothesis_id_1'
        result = get_docmap_evaluation_output_content(HYPOTHESIS_URL, hypothesis_id)
        assert result == {
            'type': 'web-page',
            'url': 'https://hypothes.is/a/hypothesis_id_1'
        }


class TestGetDocmapEvaluationContentList:
    def test_should_populate_evaluation_content_list(self):
        result = get_docmap_evaluation_content_list(
            hypothesis_id=HYPOTHESIS_ID_1,
            preprint_doi=DOI_1
        )
        assert result == [
            {
                'type': 'web-page',
                'url': f'{HYPOTHESIS_URL}{HYPOTHESIS_ID_1}'
            },
            {
                'type': 'web-page',
                'url': (
                    f'{SCIETY_ARTICLES_ACTIVITY_URL}'
                    f'{DOI_1}#hypothesis:{HYPOTHESIS_ID_1}'
                )
            },
            {
                'type': 'web-page',
                'url': (
                    f'{SCIETY_ARTICLES_EVALUATIONS_URL}'
                    f'{HYPOTHESIS_ID_1}/content'
                )
            },
            get_docmap_evaluation_output_content_for_data_hub(HYPOTHESIS_ID_1)
        ]


class TestGetDocmapEvaluationOutput:
    def test_should_populate_evaluation_output(self):
        result = get_docmap_evaluation_output(
            query_result_item=DOCMAPS_QUERY_RESULT_ITEM_1,
            manuscript_version=MANUSCRIPT_VERSION_1,
            hypothesis_id=HYPOTHESIS_ID_1,
            evaluation_suffix=EVALUATION_SUFFIX_1,
            annotation_created_timestamp=ANNOTATION_CREATED_TIMESTAMP_1,
            annotation_updated_timestamp=ANNOTATION_UPDATED_TIMESTAMP_1,
            docmap_evaluation_type='docmap_evaluation_type_1'
        )
        elife_evaluation_doi = get_elife_evaluation_doi(
            elife_doi=ELIFE_DOI_1,
            elife_doi_version_str=ELIFE_DOI_VERSION_STR_1,
            evaluation_suffix=EVALUATION_SUFFIX_1
        )
        assert result == {
            'type': 'docmap_evaluation_type_1',
            'published': ANNOTATION_CREATED_TIMESTAMP_1.isoformat(),
            'updated': ANNOTATION_UPDATED_TIMESTAMP_1.isoformat(),
            'doi': elife_evaluation_doi,
            'license': LICENSE_1,
            'url': get_elife_evaluation_doi_url(
                elife_evaluation_doi=elife_evaluation_doi,
            ),
            'content': get_docmap_evaluation_content_list(
                hypothesis_id=HYPOTHESIS_ID_1,
                preprint_doi=DOI_1
            )
        }

    def test_should_add_review_authorship_if_defined(self):
        result = get_docmap_evaluation_output(
            query_result_item=DOCMAPS_QUERY_RESULT_ITEM_1,
            manuscript_version=MANUSCRIPT_VERSION_1,
            hypothesis_id=HYPOTHESIS_ID_1,
            evaluation_suffix=EVALUATION_SUFFIX_1,
            annotation_created_timestamp=ANNOTATION_CREATED_TIMESTAMP_1,
            annotation_updated_timestamp=ANNOTATION_UPDATED_TIMESTAMP_1,
            docmap_evaluation_type=DOCMAP_EVALUATION_TYPE_FOR_REVIEW_ARTICLE,
            review_authorship=REVIEW_AUTHORSHIP_JOINT
        )
        assert result.get('_reviewAuthorship') == REVIEW_AUTHORSHIP_JOINT

    def test_should_not_add_review_authorship_if_none(self):
        result = get_docmap_evaluation_output(
            query_result_item=DOCMAPS_QUERY_RESULT_ITEM_1,
            manuscript_version=MANUSCRIPT_VERSION_1,
            hypothesis_id=HYPOTHESIS_ID_1,
            evaluation_suffix=EVALUATION_SUFFIX_1,
            annotation_created_timestamp=ANNOTATION_CREATED_TIMESTAMP_1,
            annotation_updated_timestamp=ANNOTATION_UPDATED_TIMESTAMP_1,
            docmap_evaluation_type=DOCMAP_EVALUATION_TYPE_FOR_REVIEW_ARTICLE,
            review_authorship=None
        )
        assert '_reviewAuthorship' not in result


class TestGetEvaluationsTypeFromTags:
    def test_should_return_evaluation_summary_when_summary_exist_in_tags_list(self):
        tag_list_with_summary = ['PeerReview', 'evaluationSummary']
        actual_result = get_docmap_evaluation_type_form_tags(tag_list_with_summary)
        assert actual_result == DOCMAP_EVALUATION_TYPE_FOR_EVALUATION_SUMMARY

    def test_should_return_review_article_when_review_keyword_exists_in_tags_list(self):
        tag_list_with_summary = ['PeerReview']
        actual_result = get_docmap_evaluation_type_form_tags(tag_list_with_summary)
        assert actual_result == DOCMAP_EVALUATION_TYPE_FOR_REVIEW_ARTICLE

    def test_should_return_review_article_for_review_keyword_even_there_is_undefined_tag(self):
        tag_list_with_summary = ['PeerReview', 'undefinedTag']
        actual_result = get_docmap_evaluation_type_form_tags(tag_list_with_summary)
        assert actual_result == DOCMAP_EVALUATION_TYPE_FOR_REVIEW_ARTICLE

    def test_should_return_reply_when_author_response_keyword_exists_in_tags_list(self):
        tag_list_with_summary = ['AuthorResponse']
        actual_result = get_docmap_evaluation_type_form_tags(tag_list_with_summary)
        assert actual_result == DOCMAP_EVALUATION_TYPE_FOR_REPLY

    def test_should_return_reply_when_author_response_even_there_is_review_tag(self):
        tag_list_with_summary = ['PeerReview', 'AuthorResponse']
        actual_result = get_docmap_evaluation_type_form_tags(tag_list_with_summary)
        assert actual_result == DOCMAP_EVALUATION_TYPE_FOR_REPLY

    def test_should_return_none_when_empty_tags_list(self):
        tag_list_with_summary = []
        actual_result = get_docmap_evaluation_type_form_tags(tag_list_with_summary)
        assert not actual_result

    def test_should_return_none_when_there_is_not_any_defined_tag_in_tags_list(self):
        tag_list_with_summary = ['undefinedTag']
        actual_result = get_docmap_evaluation_type_form_tags(tag_list_with_summary)
        assert not actual_result

    def test_should_raise_error_when_summary_and_author_response_in_tag_list_at_same_time(self):
        tag_list_with_summary = ['PeerReview', 'evaluationSummary', 'AuthorResponse']
        with pytest.raises(AssertionError):
            get_docmap_evaluation_type_form_tags(tag_list_with_summary)


class TestGetRelatedOrganizationDetail:
    def test_should_return_only_institution_if_country_not_defined(self):
        editor_detail_dict = {'institution': 'institution_1', 'country': None}
        result = get_related_organization_detail(editor_detail_dict)
        assert result == 'institution_1'

    def test_should_return_institution_and_country_if_both_defined(self):
        editor_detail_dict = {'institution': 'institution_1', 'country': 'country_1'}
        result = get_related_organization_detail(editor_detail_dict)
        assert result == 'institution_1, country_1'

    def test_should_return_country_if_institution_not_defined(self):
        editor_detail_dict = {'institution': None, 'country': 'country_1'}
        result = get_related_organization_detail(editor_detail_dict)
        assert result == 'country_1'

    def test_should_return_empty_string_if_both_not_defined(self):
        editor_detail_dict = {'institution': None, 'country': None}
        result = get_related_organization_detail(editor_detail_dict)
        assert not result


class TestGetDocmapAffiliationLocation:
    def test_should_populate_docmap_location_with_given_details(self):
        result = get_docmap_affiliation_location(EDITOR_DETAIL_1)
        assert result == 'editor_city_1, editor_country_1'

    def test_should_populate_docmap_location_with_only_country_if_city_none(self):
        result = get_docmap_affiliation_location({
            **EDITOR_DETAIL_1,
            'city': None
        })
        assert result == 'editor_country_1'


class TestGetDocmapAffiliation:
    def test_should_populate_affiliation_if_instutition_available(self):
        result = get_docmap_affiliation(EDITOR_DETAIL_1)
        assert result == {
            'id': 'ror_id_1',
            'type': 'organization',
            'name': 'editor_institution_1',
            'location': 'editor_city_1, editor_country_1'
        }

    def test_should_return_none_if_instutition_not_available(self):
        result = get_docmap_affiliation({
            **EDITOR_DETAIL_1,
            'institution': None
        })
        assert not result

    def test_should_return_none_for_location_if_country_none(self):
        result = get_docmap_affiliation({
            **EDITOR_DETAIL_1,
            'country': None
        })
        assert result == {
            'id': 'ror_id_1',
            'type': 'organization',
            'name': 'editor_institution_1',
            'location': None
        }

    def test_should_populate_location_only_with_country_if_city_none(self):
        result = get_docmap_affiliation({
            **EDITOR_DETAIL_1,
            'country': 'editor_country_1',
            'city': None
        })
        assert result == {
            'id': 'ror_id_1',
            'type': 'organization',
            'name': 'editor_institution_1',
            'location': 'editor_country_1'
        }

    def test_should_return_none_for_id_if_ror_id_none(self):
        result = get_docmap_affiliation({
            **EDITOR_DETAIL_1,
            'ROR_ID': None
        })
        assert result == {
            'id': None,
            'type': 'organization',
            'name': 'editor_institution_1',
            'location': 'editor_city_1, editor_country_1'
        }


class TestGetDocmapEvaluationParticipantsForEvaluationSummaryType:
    def test_should_raise_assertion_error_if_the_role_not_editor_or_senior_editor(self):
        editor_detail_dict = {'name': 'name_1', 'institution': 'institution_1', 'country': None}
        role = 'role_1'
        with pytest.raises(AssertionError):
            get_docmap_evaluation_participants_for_evaluation_summary_type(
                editor_detail=editor_detail_dict,
                role=role
            )

    def test_should_populate_participants_with_and_given_reviewing_editor_detail_(self):
        editor_detail_dict = EDITOR_DETAIL_1
        role = 'editor'
        result = get_docmap_evaluation_participants_for_evaluation_summary_type(
            editor_detail=editor_detail_dict,
            role=role
        )
        assert result == {
            'actor': {
                'type': 'person',
                'id': 'https://orcid.org/orcid_1',
                'name': 'editor_name_1',
                'firstName': 'editor_first_name_1',
                '_middleName': 'editor_middle_name_1',
                'surname': 'editor_last_name_1',
                '_relatesToOrganization': get_related_organization_detail(editor_detail_dict),
                'affiliation': get_docmap_affiliation(editor_detail_dict)
            },
            'role': 'editor'
        }

    def test_should_return_none_for_middle_name_or_id_if_they_not_defined(self):
        editor_detail_dict = {
            **EDITOR_DETAIL_1,
            'middle_name': None,
            'ORCID': None
        }
        role = 'editor'
        result = get_docmap_evaluation_participants_for_evaluation_summary_type(
            editor_detail=editor_detail_dict,
            role=role
        )
        assert result == {
            'actor': {
                'type': 'person',
                'id': None,
                'name': 'editor_name_1',
                'firstName': 'editor_first_name_1',
                '_middleName': None,
                'surname': 'editor_last_name_1',
                '_relatesToOrganization': get_related_organization_detail(editor_detail_dict),
                'affiliation': get_docmap_affiliation(editor_detail_dict)
            },
            'role': 'editor'
        }


class TestGetDocmapEvaluationParticipantsForEvalutionSummaryType:
    def test_should_populate_evaluation_participants_for_evaluation_summary_type(self):
        result = get_docmap_evaluation_participants_for_evalution_summary_type(
            editor_details_list=[EDITOR_DETAIL_1],
            senior_editor_details_list=[SENIOR_EDITOR_DETAIL_1]
        )
        assert result == [
            get_docmap_evaluation_participants_for_evaluation_summary_type(
                editor_detail=EDITOR_DETAIL_1,
                role='editor'
            ),
            get_docmap_evaluation_participants_for_evaluation_summary_type(
                editor_detail=SENIOR_EDITOR_DETAIL_1,
                role='senior-editor'
            )
        ]


class TestGetDocmapEvaluationParticipants:
    def test_should_call_func_review_article_type_when_evaluation_type_review_article(self):
        with patch.object(
            evaluation_module,
            'get_docmap_evaluation_participants_for_review_article_type'
        ) as mock:
            get_docmap_evaluation_participants(
                query_result_item=DOCMAPS_QUERY_RESULT_ITEM_1,
                manuscript_version=MANUSCRIPT_VERSION_1,
                evaluation=DOCMAPS_QUERY_RESULT_EVALUATION_1,
                docmap_evaluation_type=DOCMAP_EVALUATION_TYPE_FOR_REVIEW_ARTICLE
            )
            mock.assert_called_once()

    def test_should_call_func_evaluation_summary_type_when_evaluation_type_valuation_summary(self):
        with patch.object(
            evaluation_module,
            'get_docmap_evaluation_participants_for_evalution_summary_type'
        ) as mock:
            get_docmap_evaluation_participants(
                query_result_item=DOCMAPS_QUERY_RESULT_ITEM_1,
                manuscript_version=MANUSCRIPT_VERSION_1,
                evaluation=DOCMAPS_QUERY_RESULT_EVALUATION_1,
                docmap_evaluation_type=DOCMAP_EVALUATION_TYPE_FOR_EVALUATION_SUMMARY
            )
            mock.assert_called_once()


class TestGetFirstLineOfAnnotationContentWithoutMarkdown:
    def test_should_return_empty_string_if_content_none_or_empty(self):
        assert get_first_line_of_annotation_content_without_markdown(None) == ''
        assert get_first_line_of_annotation_content_without_markdown('') == ''

    def test_should_return_only_the_first_line(self):
        result = get_first_line_of_annotation_content_without_markdown(
            'Reviewer #1:\n\n> Joint Public Review:\nbody'
        )
        assert result == 'Reviewer #1:'

    def test_should_strip_markdown_asterisks_and_backslashes_and_whitespace(self):
        result = get_first_line_of_annotation_content_without_markdown(
            '  **R\\eviewer #2:** '
        )
        assert result == 'Reviewer #2:'


class TestGetDocmapReviewAuthorship:
    @pytest.mark.parametrize(
        'annotation_content',
        [
            'Joint Public Review:',
            '**Joint Public Review:**\n\nbody',
            'Combined Public Review:',
            'Consensus Public Review:'
        ]
    )
    def test_should_return_joint_for_joint_review_heading(self, annotation_content: str):
        result = get_docmap_review_authorship(
            evaluation={
                **REVIEW_ARTICLE_EVALUATION_1,
                'annotation_content': annotation_content
            },
            docmap_evaluation_type=DOCMAP_EVALUATION_TYPE_FOR_REVIEW_ARTICLE
        )
        assert result == REVIEW_AUTHORSHIP_JOINT

    @pytest.mark.parametrize(
        'annotation_content',
        [
            'Reviewer #1 (Public Review):',
            '**Reviewer #2 (Public review):**\n\nbody',
            'Reviewer # 2',
            'Review #2',
            'Reviewing #2',
            'reviewer#2',
            'Reviewer #1:\n\n> Joint Public Review:\nbody'
        ]
    )
    def test_should_return_individual_for_numbered_review_heading(self, annotation_content: str):
        result = get_docmap_review_authorship(
            evaluation={
                **REVIEW_ARTICLE_EVALUATION_1,
                'annotation_content': annotation_content
            },
            docmap_evaluation_type=DOCMAP_EVALUATION_TYPE_FOR_REVIEW_ARTICLE
        )
        assert result == REVIEW_AUTHORSHIP_INDIVIDUAL

    @pytest.mark.parametrize(
        'annotation_content',
        [
            None,
            '',
            'annotation_content_1',
            (
                'This Reviewed Preprint was assessed by the Reviewing Editor '
                'without further input from the original reviewers.'
            ),
            'During the revision the editors invited a third reviewer to comment.'
        ]
    )
    def test_should_return_none_for_editor_assessed_or_unrecognised_heading(
        self,
        annotation_content: str
    ):
        result = get_docmap_review_authorship(
            evaluation={
                **REVIEW_ARTICLE_EVALUATION_1,
                'annotation_content': annotation_content
            },
            docmap_evaluation_type=DOCMAP_EVALUATION_TYPE_FOR_REVIEW_ARTICLE
        )
        assert result is None

    @pytest.mark.parametrize(
        'docmap_evaluation_type',
        [DOCMAP_EVALUATION_TYPE_FOR_EVALUATION_SUMMARY, DOCMAP_EVALUATION_TYPE_FOR_REPLY]
    )
    def test_should_return_none_for_non_review_article_type(self, docmap_evaluation_type: str):
        result = get_docmap_review_authorship(
            evaluation={
                **REVIEW_ARTICLE_EVALUATION_1,
                'annotation_content': 'Joint Public Review:'
            },
            docmap_evaluation_type=docmap_evaluation_type
        )
        assert result is None


class TestGetDocmapActionsForEvaluations:
    def _get_evaluation_output(self, annotation_content: str, docmap_evaluation_type: str):
        evaluation: ApiEvaluationInput = {
            **REVIEW_ARTICLE_EVALUATION_1,
            'annotation_content': annotation_content
        }
        action = get_docmap_actions_for_evaluations(
            query_result_item=DOCMAPS_QUERY_RESULT_ITEM_1,
            manuscript_version=MANUSCRIPT_VERSION_1,
            evaluation=evaluation,
            hypothesis_id=HYPOTHESIS_ID_1,
            evaluation_suffix=EVALUATION_SUFFIX_1,
            annotation_created_timestamp=ANNOTATION_CREATED_TIMESTAMP_1,
            annotation_updated_timestamp=ANNOTATION_UPDATED_TIMESTAMP_1,
            docmap_evaluation_type=docmap_evaluation_type
        )
        return action['outputs'][0]

    def test_should_add_review_authorship_to_review_article_output(self):
        output = self._get_evaluation_output(
            annotation_content='**Joint Public Review:**\n\nbody',
            docmap_evaluation_type=DOCMAP_EVALUATION_TYPE_FOR_REVIEW_ARTICLE
        )
        assert output.get('_reviewAuthorship') == REVIEW_AUTHORSHIP_JOINT

    def test_should_not_add_review_authorship_to_reply_output(self):
        output = self._get_evaluation_output(
            annotation_content='Joint Public Review:',
            docmap_evaluation_type=DOCMAP_EVALUATION_TYPE_FOR_REPLY
        )
        assert '_reviewAuthorship' not in output


class TestGetDocmapEvaluationParticipantsForReviewArticleType:
    def test_should_return_single_anonymous_when_no_recognisable_heading(self):
        result = get_docmap_evaluation_participants_for_review_article_type(
            query_result_item=DOCMAPS_QUERY_RESULT_ITEM_1,
            manuscript_version=MANUSCRIPT_VERSION_1,
            evaluation={
                **REVIEW_ARTICLE_EVALUATION_1,
                'annotation_content': 'Some unrelated first line'
            }
        )
        assert result == [get_anonymous_reviewer_participant()]

    def test_should_fan_out_joint_review_with_anonymous_padding(self):
        manuscript_version = {
            **MANUSCRIPT_VERSION_1,
            'reviewer_details': [REVIEWER_DETAIL_1],
            'reviewer_count': 3
        }
        result = get_docmap_evaluation_participants_for_review_article_type(
            query_result_item=DOCMAPS_QUERY_RESULT_ITEM_1,
            manuscript_version=manuscript_version,
            evaluation={
                **REVIEW_ARTICLE_EVALUATION_1,
                'annotation_content': '**Joint Public Review:**'
            }
        )
        assert result == [
            get_named_reviewer_participant(REVIEWER_DETAIL_1),
            get_anonymous_reviewer_participant(),
            get_anonymous_reviewer_participant()
        ]

    def test_should_match_combined_and_consensus_keywords_for_joint_review(self):
        for keyword in ['Combined Public Review', 'Consensus Public Review']:
            manuscript_version = {
                **MANUSCRIPT_VERSION_1,
                'reviewer_details': [REVIEWER_DETAIL_1, REVIEWER_DETAIL_2],
                'reviewer_count': 2
            }
            result = get_docmap_evaluation_participants_for_review_article_type(
                query_result_item=DOCMAPS_QUERY_RESULT_ITEM_1,
                manuscript_version=manuscript_version,
                evaluation={
                    **REVIEW_ARTICLE_EVALUATION_1,
                    'annotation_content': keyword
                }
            )
            assert result == [
                get_named_reviewer_participant(REVIEWER_DETAIL_1),
                get_named_reviewer_participant(REVIEWER_DETAIL_2)
            ]

    def test_should_not_pad_joint_review_when_reviewer_count_is_none(self):
        manuscript_version = {
            **MANUSCRIPT_VERSION_1,
            'reviewer_details': [REVIEWER_DETAIL_1],
            'reviewer_count': None
        }
        result = get_docmap_evaluation_participants_for_review_article_type(
            query_result_item=DOCMAPS_QUERY_RESULT_ITEM_1,
            manuscript_version=manuscript_version,
            evaluation={
                **REVIEW_ARTICLE_EVALUATION_1,
                'annotation_content': 'Joint Public Review:'
            }
        )
        assert result == [get_named_reviewer_participant(REVIEWER_DETAIL_1)]

    def test_should_return_single_anonymous_for_joint_review_without_any_revealed_reviewer(self):
        manuscript_version = {
            **MANUSCRIPT_VERSION_1,
            'reviewer_details': [],
            'reviewer_count': 3
        }
        result = get_docmap_evaluation_participants_for_review_article_type(
            query_result_item=DOCMAPS_QUERY_RESULT_ITEM_1,
            manuscript_version=manuscript_version,
            evaluation={
                **REVIEW_ARTICLE_EVALUATION_1,
                'annotation_content': 'Joint Public Review:'
            }
        )
        assert result == [get_anonymous_reviewer_participant()]

    def test_should_name_reviewer_matching_numbered_review(self):
        manuscript_version = {
            **MANUSCRIPT_VERSION_1,
            'reviewer_details': [REVIEWER_DETAIL_1, REVIEWER_DETAIL_2],
            'reviewer_count': 2
        }
        result = get_docmap_evaluation_participants_for_review_article_type(
            query_result_item=DOCMAPS_QUERY_RESULT_ITEM_1,
            manuscript_version=manuscript_version,
            evaluation={
                **REVIEW_ARTICLE_EVALUATION_1,
                'annotation_content': 'Reviewer #2 (Public Review):'
            }
        )
        assert result == [get_named_reviewer_participant(REVIEWER_DETAIL_2)]

    def test_should_match_numbered_review_on_reviewer_number_value_not_position(self):
        manuscript_version = {
            **MANUSCRIPT_VERSION_1,
            'reviewer_details': [REVIEWER_DETAIL_2],
            'reviewer_count': 2
        }
        result = get_docmap_evaluation_participants_for_review_article_type(
            query_result_item=DOCMAPS_QUERY_RESULT_ITEM_1,
            manuscript_version=manuscript_version,
            evaluation={
                **REVIEW_ARTICLE_EVALUATION_1,
                'annotation_content': 'Reviewer #2 (Public Review):'
            }
        )
        assert result == [get_named_reviewer_participant(REVIEWER_DETAIL_2)]

    def test_should_return_anonymous_when_numbered_review_has_no_revealed_reviewer(self):
        manuscript_version = {
            **MANUSCRIPT_VERSION_1,
            'reviewer_details': [REVIEWER_DETAIL_1],
            'reviewer_count': 2
        }
        result = get_docmap_evaluation_participants_for_review_article_type(
            query_result_item=DOCMAPS_QUERY_RESULT_ITEM_1,
            manuscript_version=manuscript_version,
            evaluation={
                **REVIEW_ARTICLE_EVALUATION_1,
                'annotation_content': 'Reviewer #2 (Public Review):'
            }
        )
        assert result == [get_anonymous_reviewer_participant()]

    @pytest.mark.parametrize(
        'first_line',
        [
            'R**eviewer #2:',
            'Reviewer # 2',
            'Review #2',
            'Reviewing #2',
            'reviewer#2'
        ]
    )
    def test_should_match_malformed_numbered_headings(self, first_line: str):
        manuscript_version: ApiManuscriptVersionInput = {
            **MANUSCRIPT_VERSION_1,
            'reviewer_details': [REVIEWER_DETAIL_1, REVIEWER_DETAIL_2],
            'reviewer_count': 2
        }
        result = get_docmap_evaluation_participants_for_review_article_type(
            query_result_item=DOCMAPS_QUERY_RESULT_ITEM_1,
            manuscript_version=manuscript_version,
            evaluation={
                **REVIEW_ARTICLE_EVALUATION_1,
                'annotation_content': first_line
            }
        )
        assert result == [get_named_reviewer_participant(REVIEWER_DETAIL_2)]

    def test_should_not_attribute_quoted_reviewer_header_in_author_response_body(self):
        annotation_content = (
            'We thank the reviewers for their comments.\n\n'
            '> **Joint Public Review:**\n'
            '> The manuscript is interesting.'
        )
        manuscript_version = {
            **MANUSCRIPT_VERSION_1,
            'reviewer_details': [REVIEWER_DETAIL_1],
            'reviewer_count': 2
        }
        result = get_docmap_evaluation_participants_for_review_article_type(
            query_result_item=DOCMAPS_QUERY_RESULT_ITEM_1,
            manuscript_version=manuscript_version,
            evaluation={
                **REVIEW_ARTICLE_EVALUATION_1,
                'annotation_content': annotation_content
            }
        )
        assert result == [get_anonymous_reviewer_participant()]

    def test_should_carry_forward_reviewers_for_editor_assessed_version(self):
        earlier_version = {
            **MANUSCRIPT_VERSION_1,
            'position_in_overall_stage': 1,
            'reviewer_details': [REVIEWER_DETAIL_1, REVIEWER_DETAIL_2]
        }
        current_version = {
            **MANUSCRIPT_VERSION_2,
            'position_in_overall_stage': 2,
            'reviewer_details': []
        }
        query_result_item = {
            **DOCMAPS_QUERY_RESULT_ITEM_1,
            'manuscript_versions': [earlier_version, current_version]
        }
        result = get_docmap_evaluation_participants_for_review_article_type(
            query_result_item=query_result_item,
            manuscript_version=current_version,
            evaluation={
                **REVIEW_ARTICLE_EVALUATION_1,
                'annotation_content': (
                    'This Reviewed Preprint was assessed by the Reviewing Editor '
                    'without further input from the original reviewers.'
                )
            }
        )
        assert result == [
            get_named_reviewer_participant(REVIEWER_DETAIL_1),
            get_named_reviewer_participant(REVIEWER_DETAIL_2)
        ]

    def test_should_return_anonymous_for_editor_assessed_version_without_earlier_reviewers(self):
        earlier_version = {
            **MANUSCRIPT_VERSION_1,
            'position_in_overall_stage': 1,
            'reviewer_details': []
        }
        current_version = {
            **MANUSCRIPT_VERSION_2,
            'position_in_overall_stage': 2,
            'reviewer_details': []
        }
        query_result_item = {
            **DOCMAPS_QUERY_RESULT_ITEM_1,
            'manuscript_versions': [earlier_version, current_version]
        }
        result = get_docmap_evaluation_participants_for_review_article_type(
            query_result_item=query_result_item,
            manuscript_version=current_version,
            evaluation={
                **REVIEW_ARTICLE_EVALUATION_1,
                'annotation_content': (
                    'assessed by the Reviewing Editor without further input '
                    'from the original reviewers'
                )
            }
        )
        assert result == [get_anonymous_reviewer_participant()]

    def test_should_stay_anonymous_for_invited_a_third_reviewer_note(self):
        earlier_version = {
            **MANUSCRIPT_VERSION_1,
            'position_in_overall_stage': 1,
            'reviewer_details': [REVIEWER_DETAIL_1, REVIEWER_DETAIL_2]
        }
        current_version = {
            **MANUSCRIPT_VERSION_2,
            'position_in_overall_stage': 2,
            'reviewer_details': []
        }
        query_result_item = {
            **DOCMAPS_QUERY_RESULT_ITEM_1,
            'manuscript_versions': [earlier_version, current_version]
        }
        result = get_docmap_evaluation_participants_for_review_article_type(
            query_result_item=query_result_item,
            manuscript_version=current_version,
            evaluation={
                **REVIEW_ARTICLE_EVALUATION_1,
                'annotation_content': (
                    'During the revision the editors invited a third reviewer to comment.'
                )
            }
        )
        assert result == [get_anonymous_reviewer_participant()]


class TestGetRpMecaPathAction:
    def test_should_return_action_for_rp_meca_path(self):
        result = get_rp_meca_path_action(
            query_result_item=DOCMAPS_QUERY_RESULT_ITEM_1,
            manuscript_version=MANUSCRIPT_VERSION_1
        )
        assert result == {
            'participants': [],
            'outputs': [{
                'type': 'preprint',
                'identifier': 'manuscript_id_1',
                'doi': get_elife_manuscript_version_doi(ELIFE_DOI_VERSION_STR_1, ELIFE_DOI_1),
                'versionIdentifier': ELIFE_DOI_VERSION_STR_1,
                'license': LICENSE_1,
                'content': [
                    {
                        'type': 'computer-file',
                        'url': RP_MECA_PATH_1
                    }
                ]
            }]
        }
