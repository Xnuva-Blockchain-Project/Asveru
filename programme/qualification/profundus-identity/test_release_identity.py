# SPDX-License-Identifier: MIT
import pathlib
import unittest

CORE = pathlib.Path(__file__).resolve().parents[3] / "aurzola-core"

class ReleaseIdentityTests(unittest.TestCase):
    def test_public_version_separated_from_compatibility(self):
        cmake = (CORE / "CMakeLists.txt").read_text()
        config = (CORE / "cmake/xnuva-build-config.h.in").read_text()
        version = (CORE / "src/clientversion.cpp").read_text()
        for line in ('set(AURZOLA_RELEASE_VERSION "1.0.0-transition3-dev")',
                     'set(CLIENT_VERSION_MAJOR 31)', 'set(CLIENT_VERSION_MINOR 1)',
                     'set(CLIENT_VERSION_BUILD 0)', 'set(CLIENT_VERSION_IS_RELEASE "false")'):
            self.assertIn(line, cmake)
        self.assertIn('#define AURZOLA_RELEASE_VERSION "@AURZOLA_RELEASE_VERSION@"', config)
        self.assertIn('#define BUILD_DESC "v" AURZOLA_RELEASE_VERSION', version)
        self.assertIn('FormatVersion(nClientVersion)', version)
        self.assertIn('The Bitcoin Core developers', version)

if __name__ == "__main__":
    unittest.main()
