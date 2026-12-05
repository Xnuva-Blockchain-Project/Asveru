// Copyright (c) 2009-present The Bitcoin Core developers
// Distributed under the MIT software license, see the accompanying
// file COPYING or http://www.opensource.org/licenses/mit-license.php.

#include <bitcoin-build-config.h> // IWYU pragma: keep

#include <interfaces/init.h>
#include <interfaces/node.h>
#include <qt/bitcoin.h>
#include <qt/guiconstants.h>
#include <qt/test/apptests.h>
#include <qt/test/optiontests.h>
#include <qt/test/rpcnestedtests.h>
#include <qt/test/uritests.h>
#include <test/util/setup_common.h>
#include <util/chaintype.h>

#ifdef ENABLE_WALLET
#include <qt/test/addressbooktests.h>
#include <qt/test/wallettests.h>
#endif // ENABLE_WALLET

#include <QApplication>
#include <QByteArray>
#include <QDebug>
#include <QObject>
#include <QSettings>
#include <QTest>

#include <functional>

const std::function<void(const std::string&)> G_TEST_LOG_FUN{};

const std::function<std::vector<const char*>()> G_TEST_COMMAND_LINE_ARGUMENTS{};

const std::function<std::string()> G_TEST_GET_FULL_NAME{};

// This is all you need to run all the tests
int main(int argc, char* argv[])
{
    // Explicit diagnostic selector. With no selector, preserve the original
    // integrated six-suite test order and behaviour.
    const QByteArray suite = qgetenv("ASVERU_QT_TEST_SUITE");
    if (!suite.isEmpty() && suite != "app" && suite != "options" &&
        suite != "uri" && suite != "rpc"
#ifdef ENABLE_WALLET
        && suite != "wallet" && suite != "addressbook"
#endif
    ) {
        qCritical() << "Unknown ASVERU_QT_TEST_SUITE:" << suite;
        return 2;
    }
    const auto selected = [&](const char* name) { return suite.isEmpty() || suite == name; };
    qInfo() << "GUI qualification setup, suite:" << suite;

    // Initialize persistent globals with the testing setup state for sanity.
    // E.g. -datadir in gArgs is set to a temp directory dummy value (instead
    // of defaulting to the default datadir), or globalChainParams is set to
    // regtest params.
    //
    // All tests must use their own testing setup (if needed).
    fs::create_directories([] {
        BasicTestingSetup dummy{ChainType::REGTEST};
        return gArgs.GetDataDirNet() / "blocks";
    }());

    std::unique_ptr<interfaces::Init> init = interfaces::MakeGuiInit(argc, argv);
    gArgs.ForceSetArg("-listen", "0");
    gArgs.ForceSetArg("-listenonion", "0");
    gArgs.ForceSetArg("-discover", "0");
    gArgs.ForceSetArg("-dnsseed", "0");
    gArgs.ForceSetArg("-fixedseeds", "0");
    gArgs.ForceSetArg("-natpmp", "0");

    std::string error;
    if (!gArgs.ReadConfigFiles(error, true)) qWarning() << error.c_str();

    // Prefer the "minimal" platform for the test instead of the normal default
    // platform ("xcb", "windows", or "cocoa") so tests can't unintentionally
    // interfere with any background GUIs and don't require extra resources.
    #if defined(WIN32)
        if (getenv("QT_QPA_PLATFORM") == nullptr) _putenv_s("QT_QPA_PLATFORM", "minimal");
    #else
        setenv("QT_QPA_PLATFORM", "minimal", 0 /* overwrite */);
    #endif


    QCoreApplication::setOrganizationName(QAPP_ORG_NAME);
    QCoreApplication::setApplicationName(QAPP_APP_NAME_DEFAULT "-test");

    int num_test_failures{0};

    {
        BitcoinApplication app;
        app.createNode(*init);

        if (selected("app")) {
            qInfo() << "BEGIN GUI suite app";
            AppTests app_tests(app);
            num_test_failures += QTest::qExec(&app_tests);
            qInfo() << "END GUI suite app" << num_test_failures;
        }
        if (selected("options")) {
            qInfo() << "BEGIN GUI suite options";
            OptionTests options_tests(app.node());
            num_test_failures += QTest::qExec(&options_tests);
            qInfo() << "END GUI suite options" << num_test_failures;
        }
        if (selected("uri")) {
            qInfo() << "BEGIN GUI suite uri";
            URITests test1;
            num_test_failures += QTest::qExec(&test1);
            qInfo() << "END GUI suite uri" << num_test_failures;
        }
        if (selected("rpc")) {
            qInfo() << "BEGIN GUI suite rpc";
            RPCNestedTests test3(app.node());
            num_test_failures += QTest::qExec(&test3);
            qInfo() << "END GUI suite rpc" << num_test_failures;
        }
#ifdef ENABLE_WALLET
        if (selected("wallet")) {
            qInfo() << "BEGIN GUI suite wallet";
            WalletTests test5(app.node());
            num_test_failures += QTest::qExec(&test5);
            qInfo() << "END GUI suite wallet" << num_test_failures;
        }
        if (selected("addressbook")) {
            qInfo() << "BEGIN GUI suite addressbook";
            AddressBookTests test6(app.node());
            num_test_failures += QTest::qExec(&test6);
            qInfo() << "END GUI suite addressbook" << num_test_failures;
        }
#endif

        if (num_test_failures) {
            qWarning("\nFailed tests: %d\n", num_test_failures);
        } else {
            qDebug("\nAll tests passed.\n");
        }
    }

    QSettings settings;
    settings.clear();

    return num_test_failures;
}
