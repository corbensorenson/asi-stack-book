import unittest
from scripts.authorize_pages_run import authorize, REPO, BUILD


class Promotion(unittest.TestCase):
    def test_matrix(self):
        source = dict(full_name=REPO)
        run = dict(id=123, run_attempt=1, repository=source, head_repository=source,
                   head_branch="main", path=BUILD, status="completed", conclusion="success",
                   event="push", head_sha="a"*40)
        env = dict(GITHUB_REPOSITORY=REPO, GITHUB_EVENT_NAME="workflow_dispatch",
                   GITHUB_RUN_ATTEMPT="1", GITHUB_REF="refs/heads/main",
                   APPROVED_SHA="a"*40, GITHUB_SHA="a"*40, TESTED_RUN="123")
        self.assertTrue(authorize(env, run))
        self.assertTrue(authorize(env, dict(run, event="workflow_dispatch")))
        for field, value in dict(head_sha="b"*40, id=42, run_attempt=2, conclusion="failure",
                                 path="other.yml", status="queued", head_branch="feature",
                                 event="pull_request", head_repository=dict(full_name="other")).items():
            with self.subTest(field=field):
                self.assertFalse(authorize(env, dict(run, **{field:value})))
        for event in ("push", "workflow_run", "pull_request"):
            self.assertFalse(authorize(dict(env, GITHUB_EVENT_NAME=event), run))
        self.assertFalse(authorize(dict(env, GITHUB_RUN_ATTEMPT="2"), run))
        self.assertFalse(authorize(dict(env, APPROVED_SHA=""), run))
