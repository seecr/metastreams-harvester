## begin license ##
#
# "Metastreams Harvester" is a fork of Meresco Harvester that demonstrates
# the translation of traditional metadata into modern events streams.
#
# Copyright (C) 2006-2007 SURFnet B.V. http://www.surfnet.nl
# Copyright (C) 2007-2008 SURF Foundation. http://www.surf.nl
# Copyright (C) 2007-2011 Seek You Too (CQ2) http://www.cq2.nl
# Copyright (C) 2007-2009 Stichting Kennisnet Ict op school. http://www.kennisnetictopschool.nl
# Copyright (C) 2009 Tilburg University http://www.uvt.nl
# Copyright (C) 2010-2012, 2015, 2020-2021 Stichting Kennisnet https://www.kennisnet.nl
# Copyright (C) 2012, 2015, 2020-2022 Seecr (Seek You Too B.V.) https://seecr.nl
# Copyright (C) 2020-2021 Data Archiving and Network Services https://dans.knaw.nl
# Copyright (C) 2020-2021 SURF https://www.surf.nl
# Copyright (C) 2020-2021 The Netherlands Institute for Sound and Vision https://beeldengeluid.nl
#
# This file is part of "Metastreams Harvester"
#
# "Metastreams Harvester" is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.
#
# "Metastreams Harvester" is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with "Metastreams Harvester"; if not, write to the Free Software
# Foundation, Inc., 51 Franklin St, Fifth Floor, Boston, MA  02110-1301  USA
#
## end license ##

from os.path import join
from sys import exc_info
from meresco.components.json import JsonDict
from meresco.harvester._state import State, getResumptionToken, getStartDate
from seecr.test import SeecrTestCase
from seecr.zulutime import ZuluTime

from contextlib import contextmanager
import pathlib


class StateTest(SeecrTestCase):
    def setUp(self):
        SeecrTestCase.setUp(self)
        self.statePath = self.tmp_path / "state"
        self.statePath.mkdir()
        self.logPath = self.tmp_path / "log"

    @contextmanager
    def _State(self, name):
        _state = State(self.statePath, self.logPath, name)
        try:
            yield _state
        finally:
            _state.close()

    def assertRepoStats(self, expected):
        with open(join(self.statePath, "repo.stats")) as fp:
            self.assertEqual(expected, fp.read())

    def testReadStartDateFromLogLine(self):
        logline = " Started: 2005-01-02 16:12:56, Harvested/Uploaded: 199/ 200, Done: 2005-01-02 16:13:45, ResumptionToken: ^^^oai_dc^45230"
        self.assertEqual("2005-01-02", getStartDate(logline))
        logline = "Started: 2005-03-23 16:12:56, Harvested/Uploaded: 199/ 200, Done: 2005-01-02 16:13:45, ResumptionToken: ^^^oai_dc^45230"
        self.assertEqual("2005-03-23", getStartDate(logline))
        logline = "Started: 1999-12-01 16:37:41, Harvested/Uploaded: 113/  113, Done: 2004-12-31 16:39:15, ResumptionToken: ga+hier+verder\n"
        self.assertEqual("1999-12-01", getStartDate(logline))

    def testReadResumptionTokenFromStats(self):
        logline = " Started: 2005-01-02 16:12:56, Harvested/Uploaded: 199/ 200, Done: 2005-01-02 16:13:45, ResumptionToken: ^^^oai_dc^45230"
        self.assertEqual("^^^oai_dc^45230", getResumptionToken(logline))
        logline = "Started: 1999-12-01 16:37:41, Harvested/Uploaded:   113/  113, Error: XXX\n"
        self.assertEqual(None, getResumptionToken(logline))
        logline = " Started: 2005-01-02 16:12:56, Harvested/Uploaded: 199/ 200, Done: 2005-01-02 16:13:45, ResumptionToken: None"
        self.assertEqual(None, getResumptionToken(logline))
        logline = " Started: 2005-01-02 16:12:56, Harvested/Uploaded: 199/ 200, Done: 2005-01-02 16:13:45, ResumptionToken: ^^^oai_dc^45230\n"
        self.assertEqual("^^^oai_dc^45230", getResumptionToken(logline))
        logline = " Started: 2005-01-02 16:12:56, Harvested/Uploaded: 199/ 200, Done: 2005-01-02 16:13:45, ResumptionToken: ^^^oai_dc^452 30\n"
        self.assertEqual("^^^oai_dc^452 30", getResumptionToken(logline))

    def testNoRepeatedNewlines(self):
        with self._State("repository"):
            pass
        repoStatFile = self.statePath / "repository.stats"
        self.assertFalse(repoStatFile.is_file())

        with self._State("repository") as s:
            s._write("line")
        self.assertEqual("line\n", repoStatFile.read_text())

        with self._State("repository"):
            pass
        self.assertEqual("line\n", repoStatFile.read_text())

    def testStartDateFromLastFirstBatch(self):
        with open(join(self.statePath, "repository.stats"), "w") as f:
            f.write(
                """Started: 2005-01-02 16:08:56, Harvested/Uploaded/Deleted/Total: 1/2/3/4, Done: 2005-01-02 16:09:45, ResumptionToken: ^^^oai_dc^45230
Started: 2005-01-03 16:10:56, Harvested/Uploaded/Deleted/Total: 1/2/3/4, Done: 2005-01-03 16:11:45, ResumptionToken:
Started: 2005-01-04 16:12:56, Harvested/Uploaded/Deleted/Total: 1/2/3/4, Done: 2005-01-04 16:13:45, ResumptionToken: ^^^oai_dc^45231
Started: 2005-01-05 16:14:56, Harvested/Uploaded/Deleted/Total: 1/2/3/4, Done: 2005-01-05 16:15:45, ResumptionToken: ^^^oai_dc^45232
Started: 2005-01-06 16:16:56, Harvested/Uploaded/Deleted/Total: 1/2/3/4, Done: 2005-01-06 16:17:45, ResumptionToken:
"""
            )
        with self._State("repository") as s:
            self.assertEqual("2005-01-04", s.from_)

    def testStartDateFromLastFirstBatchWihoutResumptionToken(self):
        with open(join(self.statePath, "repository.stats"), "w") as f:
            f.write(
                """Started: 2005-01-02 16:08:56, Harvested/Uploaded/Deleted/Total: 1/2/3/4, Done: 2005-01-02 16:09:45, ResumptionToken: ^^^oai_dc^45230
Started: 2005-01-03 16:10:56, Harvested/Uploaded/Deleted/Total: 1/2/3/4, Done: 2005-01-03 16:11:45, ResumptionToken:
Started: 2005-01-04 16:12:56, Harvested/Uploaded/Deleted/Total: 1/2/3/4, Done: 2005-01-04 16:13:45, ResumptionToken: ^^^oai_dc^45231
Started: 2005-01-05 16:14:56, Harvested/Uploaded/Deleted/Total: 1/2/3/4, Done: 2005-01-05 16:15:45, ResumptionToken: ^^^oai_dc^45232
Started: 2005-01-06 16:16:56, Harvested/Uploaded/Deleted/Total: 1/2/3/4, Done: 2005-01-06 16:17:45, ResumptionToken:
Started: 2005-01-07 16:18:56, Harvested/Uploaded/Deleted/Total: 1/2/3/4, Done: 2005-01-07 16:19:45, ResumptionToken:
"""
            )
        with self._State("repository") as s:
            self.assertEqual("2005-01-07", s.from_)

    def testStartDateFromNewFromFile(self):
        with open(join(self.statePath, "repository.stats"), "w") as f:
            f.write(
                """Started: 2005-01-03 16:10:56, Harvested/Uploaded/Deleted/Total: 1/2/3/4, Done: 2005-01-03 16:11:45, ResumptionToken:
Started: 2005-01-04 16:12:56, Harvested/Uploaded/Deleted/Total: 1/2/3/4, Done: 2005-01-04 16:13:45, ResumptionToken: ^^^oai_dc^45231
Started: 2005-01-06 16:16:56, Harvested/Uploaded/Deleted/Total: 1/2/3/4, Done: 2005-01-06 16:17:45, ResumptionToken:
"""
            )

        with open(join(self.statePath, "repository.next"), "w") as f:
            f.write('{"from": "2012-01-01T09:00:00Z"}')

        with self._State("repository") as s:
            self.assertEqual("2012-01-01T09:00:00Z", s.from_)

    def testLastSuccessfulHarvestTime(self):
        with open(join(self.statePath, "repository.next"), "w") as f:
            f.write('{"from": "2020-12-21T01:42:24.403578+01:00"}')
        with self._State("repository") as s:
            self.assertEqual(
                ZuluTime("2020-12-21T00:42:24Z").zulu(),
                s.getLastSuccessfulHarvestTime().zulu(),
            )

    def testNoStartDateIfLastLogLineIsDeletedIds(self):
        with open(join(self.statePath, "repository.stats"), "w") as f:
            f.write(
                """Started: 2005-01-03 16:10:56, Harvested/Uploaded/Deleted/Total: 1/2/3/4, Done: 2005-01-03 16:11:45, ResumptionToken:
Started: 2005-01-04 16:12:56, Harvested/Uploaded/Deleted/Total: 1/2/3/4, Done: 2005-01-04 16:13:45, ResumptionToken: ^^^oai_dc^45231
Started: 2005-01-06 16:16:56, Harvested/Uploaded/Deleted/Total: 1/2/3/4, Done: 2005-01-06 16:17:45, ResumptionToken:
Started: 2005-01-07 16:18:56, Harvested/Uploaded/Deleted/Total: 0/0/0/0, Done: Deleted all ids
"""
            )

        with self._State("repository") as s:
            self.assertEqual(None, s.from_)
            self.assertEqual(None, s.token)

        # and now with 'ids' misspelled as used to be the case
        with open(join(self.statePath, "repository.stats"), "w") as f:
            f.write(
                """Started: 2005-01-03 16:10:56, Harvested/Uploaded/Deleted/Total: 1/2/3/4, Done: 2005-01-03 16:11:45, ResumptionToken:
Started: 2005-01-04 16:12:56, Harvested/Uploaded/Deleted/Total: 1/2/3/4, Done: 2005-01-04 16:13:45, ResumptionToken: ^^^oai_dc^45231
Started: 2005-01-06 16:16:56, Harvested/Uploaded/Deleted/Total: 1/2/3/4, Done: 2005-01-06 16:17:45, ResumptionToken:
Started: 2005-01-07 16:18:56, Harvested/Uploaded/Deleted/Total: 0/0/0/0, Done: Deleted all id's
"""
            )

        with self._State("repository") as s:
            self.assertEqual(None, s.from_)
            self.assertEqual(None, s.token)

    def testMarkHarvested(self):
        with self._State("repo") as state:
            state.getZTime = lambda: ZuluTime("2012-08-13T12:15:00Z")
            self.assertEqual([0, 0], event_counts(state, "started", "harvested"))
            state.markStarted()
            self.assertEqual([1, 0], event_counts(state, "started", "harvested"))
            state.markHarvested(
                (9999, 9999, 9999, 9999), "resumptionToken", "2012-08-13T12:14:00"
            )
            self.assertEqual([1, 1], event_counts(state, "started", "harvested"))

        self.assertRepoStats(
            "Started: 2012-08-13 12:15:00, Harvested/Uploaded/Deleted/Total: 9999/9999/9999/9999, Done: 2012-08-13 12:15:00, ResumptionToken: resumptionToken\n"
        )
        self.assertEqual(
            {
                "from": "2012-08-13T12:14:00",
                "resumptionToken": "resumptionToken",
                "lastSuccessfulHarvest": "2012-08-13T12:15:00Z",
            },
            JsonDict.load(self.statePath / "repo.next"),
        )
        self.assertEqual(
            {"changedate": "2012-08-13 12:15:00", "status": "Ok", "message": ""},
            JsonDict.load(self.statePath / "repo.running"),
        )

        with self._State("repo") as state:
            self.assertEqual("2012-08-13T12:14:00", state.from_)
            self.assertEqual("resumptionToken", state.token)

            state.getZTime = lambda: ZuluTime("2012-08-13T12:17:00Z")
            self.assertEqual([1, 1], event_counts(state, "started", "harvested"))
            state.markStarted()
            self.assertEqual([2, 1], event_counts(state, "started", "harvested"))
            state.markHarvested(
                (9999, 9999, 9999, 9999), "newToken", "2012-08-13T12:16:00Z"
            )
            self.assertEqual([2, 2], event_counts(state, "started", "harvested"))

        self.assertRepoStats(
            """Started: 2012-08-13 12:15:00, Harvested/Uploaded/Deleted/Total: 9999/9999/9999/9999, Done: 2012-08-13 12:15:00, ResumptionToken: resumptionToken
Started: 2012-08-13 12:17:00, Harvested/Uploaded/Deleted/Total: 9999/9999/9999/9999, Done: 2012-08-13 12:17:00, ResumptionToken: newToken
"""
        )
        self.assertEqual(
            {
                "from": "2012-08-13T12:14:00",
                "resumptionToken": "newToken",
                "lastSuccessfulHarvest": "2012-08-13T12:17:00Z",
            },
            JsonDict.load(join(self.statePath, "repo.next")),
        )
        self.assertEqual(
            {"changedate": "2012-08-13 12:15:00", "status": "Ok", "message": ""},
            JsonDict.load(join(self.statePath, "repo.running")),
        )

        with self._State("repo") as state:
            self.assertEqual("2012-08-13T12:14:00", state.from_)
            self.assertEqual("newToken", state.token)
            state.getZTime = lambda: ZuluTime("2012-08-13T12:20:00Z")
            state.verbose = True
            state.markStarted()
            state.markHarvested(
                (9999, 9999, 9999, 9999),
                token=None,
                responseDate="2012-08-13T12:19:00Z",
            )
            self.assertEqual([3, 3], event_counts(state, "started", "harvested"))

        self.assertEqual(
            {
                "from": "2012-08-13T12:14:00",
                "resumptionToken": "",
                "lastSuccessfulHarvest": "2012-08-13T12:20:00Z",
            },
            JsonDict.load(join(self.statePath, "repo.next")),
        )
        self.assertEqual(
            {"changedate": "2012-08-13 12:15:00", "status": "Ok", "message": ""},
            JsonDict.load(join(self.statePath, "repo.running")),
        )

    def testMarkDeleted(self):
        with self._State("repo") as state:
            state.getZTime = lambda: ZuluTime("2012-08-13T12:15:00Z")
            state.markStarted()
            state.markHarvested(
                (9999, 9999, 9999, 9999), "resumptionToken", "2012-08-13T12:14:00"
            )
            self.assertEqual([1, 0], event_counts(state, "harvested", "deleted"))

        self.assertRepoStats(
            "Started: 2012-08-13 12:15:00, Harvested/Uploaded/Deleted/Total: 9999/9999/9999/9999, Done: 2012-08-13 12:15:00, ResumptionToken: resumptionToken\n"
        )
        self.assertEqual(
            {
                "from": "2012-08-13T12:14:00",
                "resumptionToken": "resumptionToken",
                "lastSuccessfulHarvest": "2012-08-13T12:15:00Z",
            },
            JsonDict.load(join(self.statePath, "repo.next")),
        )

        self.assertEqual(
            {"changedate": "2012-08-13 12:15:00", "status": "Ok", "message": ""},
            JsonDict.load(join(self.statePath, "repo.running")),
        )

        with self._State("repo") as state:
            state.getZTime = lambda: ZuluTime("2012-08-13T12:17:00Z")
            state.markDeleted()

        self.assertRepoStats(
            """Started: 2012-08-13 12:15:00, Harvested/Uploaded/Deleted/Total: 9999/9999/9999/9999, Done: 2012-08-13 12:15:00, ResumptionToken: resumptionToken
Started: 2012-08-13 12:17:00, Harvested/Uploaded/Deleted/Total: 0/0/0/0, Done: Deleted all ids.
"""
        )
        self.assertEqual(
            {"from": "", "resumptionToken": "", "lastSuccessfulHarvest": None},
            JsonDict.load(join(self.statePath, "repo.next")),
        )
        self.assertEqual(
            {"changedate": "2012-08-13 12:15:00", "status": "Ok", "message": ""},
            JsonDict.load(join(self.statePath, "repo.running")),
        )

    def testSetToLastCleanState(self):
        with self._State("repo") as state:
            state.getZTime = lambda: ZuluTime("2012-08-13T12:15:00Z")
            state.markStarted()
            state.markHarvested((9999, 9999, 9999, 9999), "", "2012-08-13T12:14:00")
        with self._State("repo") as state:
            state.getZTime = lambda: ZuluTime("2012-08-14T12:17:00Z")
            state.markStarted()
            state.markHarvested(
                (9999, 9999, 9999, 9999), "resumptionToken", "2012-08-14T12:16:00"
            )
        with self._State("repo") as state:
            state.getZTime = lambda: ZuluTime("2012-08-15T12:19:00Z")
            state.setToLastCleanState()
        self.assertRepoStats(
            """Started: 2012-08-13 12:15:00, Harvested/Uploaded/Deleted/Total: 9999/9999/9999/9999, Done: 2012-08-13 12:15:00, ResumptionToken: \nStarted: 2012-08-14 12:17:00, Harvested/Uploaded/Deleted/Total: 9999/9999/9999/9999, Done: 2012-08-14 12:17:00, ResumptionToken: resumptionToken
Started: 2012-08-15 12:19:00, Done: Reset to last clean state. ResumptionToken: \n"""
        )
        self.assertEqual(
            {
                "from": "2012-08-14T12:16:00",
                "resumptionToken": "",
                "lastSuccessfulHarvest": "2012-08-15T12:19:00Z",
            },
            JsonDict.load(join(self.statePath, "repo.next")),
        )

    def testMarkException(self):
        with self._State("repo") as state:
            state.getZTime = lambda: ZuluTime("2012-08-13T12:15:00Z")
            state.markStarted()
            state.markHarvested(
                (9999, 9999, 9999, 9999), "resumptionToken", "2012-08-13T12:14:00"
            )
            self.assertEqual(
                [1, 0, 1], event_counts(state, "started", "errors", "harvested")
            )

        self.assertRepoStats(
            "Started: 2012-08-13 12:15:00, Harvested/Uploaded/Deleted/Total: 9999/9999/9999/9999, Done: 2012-08-13 12:15:00, ResumptionToken: resumptionToken\n"
        )
        self.assertEqual(
            {
                "from": "2012-08-13T12:14:00",
                "resumptionToken": "resumptionToken",
                "lastSuccessfulHarvest": "2012-08-13T12:15:00Z",
            },
            JsonDict.load(join(self.statePath, "repo.next")),
        )
        self.assertEqual(
            {"changedate": "2012-08-13 12:15:00", "status": "Ok", "message": ""},
            JsonDict.load(join(self.statePath, "repo.running")),
        )

        with self._State("repo") as state:
            state.getZTime = lambda: ZuluTime("2012-08-13T12:17:00Z")
            state.markStarted()
            try:
                raise ValueError("whatever")
            except:
                exType, exValue, exTraceback = exc_info()
                state.markException(exType, exValue, (9999, 9999, 9999, 9999))
            self.assertEqual(
                [2, 1, 1], event_counts(state, "started", "errors", "harvested")
            )
        self.assertRepoStats(
            """Started: 2012-08-13 12:15:00, Harvested/Uploaded/Deleted/Total: 9999/9999/9999/9999, Done: 2012-08-13 12:15:00, ResumptionToken: resumptionToken
Started: 2012-08-13 12:17:00, Harvested/Uploaded/Deleted/Total: 9999/9999/9999/9999, Error: <class 'ValueError'>: whatever
"""
        )
        self.assertEqual(
            {
                "changedate": "2012-08-13 12:17:00",
                "status": "Error",
                "message": "whatever",
            },
            JsonDict.load(join(self.statePath, "repo.running")),
        )

    def testMarkHarvesterAfterExceptionChange(self):
        with self._State("repo") as state:
            state.getZTime = lambda: ZuluTime("2012-08-13T12:15:00Z")
            state.markStarted()
            try:
                raise ValueError("whatever")
            except:
                exType, exValue, exTraceback = exc_info()
                state.markException(exType, exValue, (100, 80, 20, 93))
            self.assertEqual(
                [100, 80, 20],
                event_counts(
                    state, "records_harvested", "records_uploaded", "records_deleted"
                ),
            )
        self.assertEqual(
            {
                "changedate": "2012-08-13 12:15:00",
                "status": "Error",
                "message": "whatever",
            },
            JsonDict.load(join(self.statePath, "repo.running")),
        )

        with self._State("repo") as state:
            state.getZTime = lambda: ZuluTime("2012-08-13T12:17:00Z")
            state.markStarted()
            state.markHarvested(
                (42, 31, 11, 135), "resumptionToken", "2012-08-13T12:14:00"
            )
            self.assertEqual(
                [142, 111, 31],
                event_counts(
                    state, "records_harvested", "records_uploaded", "records_deleted"
                ),
            )
        self.assertEqual(
            {"changedate": "2012-08-13 12:17:00", "status": "Ok", "message": ""},
            JsonDict.load(join(self.statePath, "repo.running")),
        )

    def testMarkDeletedAfterExceptionChange(self):
        with self._State("repo") as state:
            state.getZTime = lambda: ZuluTime("2012-08-13T12:15:00Z")
            state.markStarted()
            try:
                raise ValueError("whatever")
            except:
                exType, exValue, exTraceback = exc_info()
                state.markException(exType, exValue, (9999, 9999, 9999, 9999))
        self.assertEqual(
            {
                "changedate": "2012-08-13 12:15:00",
                "status": "Error",
                "message": "whatever",
            },
            JsonDict.load(join(self.statePath, "repo.running")),
        )

        with self._State("repo") as state:
            state.getZTime = lambda: ZuluTime("2012-08-13T12:17:00Z")
            state.markStarted()
            state.markDeleted()
        self.assertEqual(
            {"changedate": "2012-08-13 12:17:00", "status": "Ok", "message": ""},
            JsonDict.load(join(self.statePath, "repo.running")),
        )

    def testMarkExceptionChange(self):
        with self._State("repo") as state:
            state.getZTime = lambda: ZuluTime("2012-08-13T12:15:00Z")
            state.markStarted()
            try:
                raise ValueError("the same exception")
            except:
                exType, exValue, exTraceback = exc_info()
                state.markException(exType, exValue, (9999, 9999, 9999, 9999))
        self.assertEqual(
            {
                "changedate": "2012-08-13 12:15:00",
                "status": "Error",
                "message": "the same exception",
            },
            JsonDict.load(join(self.statePath, "repo.running")),
        )

        with self._State("repo") as state:
            state.getZTime = lambda: ZuluTime("2012-08-13T12:17:00Z")
            state.markStarted()
            try:
                raise ValueError("the same exception")
            except:
                exType, exValue, exTraceback = exc_info()
                state.markException(exType, exValue, (9999, 9999, 9999, 9999))
        self.assertEqual(
            {
                "changedate": "2012-08-13 12:15:00",
                "status": "Error",
                "message": "the same exception",
            },
            JsonDict.load(join(self.statePath, "repo.running")),
        )

        with self._State("repo") as state:
            state.getZTime = lambda: ZuluTime("2012-08-13T12:19:00Z")
            state.markStarted()
            try:
                raise ValueError("the other exception")
            except:
                exType, exValue, exTraceback = exc_info()
                state.markException(exType, exValue, (9999, 9999, 9999, 9999))
        self.assertEqual(
            {
                "changedate": "2012-08-13 12:19:00",
                "status": "Error",
                "message": "the other exception",
            },
            JsonDict.load(join(self.statePath, "repo.running")),
        )

    def testGetLastSuccessfulHarvestTime(self):
        with self._State("repo") as state:
            self.assertEqual(None, state.from_)
            self.assertEqual(None, state.lastSuccessfulHarvest)

            self.assertEqual(None, state.getLastSuccessfulHarvestTime())

            state.from_ = "2019-01-01"
            self.assertEqual(
                ZuluTime("2019-01-01T00:00:00Z"), state.getLastSuccessfulHarvestTime()
            )

    def testClosedAndReopen(self):
        with self._State("repo") as state:
            log = state.getHarvesterLog()
            log.close()
            state.markDeleted()
            state.close()
            # do not crash


def event_counts(state, *keys):
    e = state.eventCounts()
    return [e[k] for k in keys]
