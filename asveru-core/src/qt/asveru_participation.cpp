// SPDX-License-Identifier: MIT
#include <qt/asveru_participation.h>
#include <qt/walletmodel.h>
#include <chainparams.h>
#include <consensus/params.h>
#include <interfaces/node.h>
#include <interfaces/wallet.h>
#include <univalue.h>
#include <util/chaintype.h>

#include <QComboBox>
#include <QDateTime>
#include <QFileDialog>
#include <QFileInfo>
#include <QFormLayout>
#include <QGroupBox>
#include <QHideEvent>
#include <QInputDialog>
#include <QLabel>
#include <QLineEdit>
#include <QMessageBox>
#include <QPointer>
#include <QPushButton>
#include <QRegularExpression>
#include <QStringList>
#include <QUrl>
#include <QVBoxLayout>
#include <cstdint>
#include <limits>
#include <stdexcept>
#include <utility>

namespace {
QLabel* textLabel(QWidget* parent, const QString& text={})
{
    auto* label=new QLabel(text,parent);
    label->setTextFormat(Qt::PlainText);
    label->setWordWrap(true);
    return label;
}
void heading(QVBoxLayout* layout, QWidget* parent, const QString& title)
{
    auto* label=textLabel(parent,title);
    auto font=label->font();
    font.setBold(true);
    font.setPointSize(font.pointSize()+4);
    label->setFont(font);
    layout->addWidget(label);
}
std::string walletUri(const WalletModel& model)
{
    return "/wallet/"+QUrl::toPercentEncoding(model.getWalletName()).toStdString();
}
bool localWallet(WalletModel* wallet)
{
    return wallet && !wallet->wallet().privateKeysDisabled() &&
        !wallet->wallet().hasExternalSigner();
}
bool stakeNetworkReady(interfaces::Node& node)
{
    if(!node.context() || node.shutdownRequested() || node.isLoadingBlocks()) return false;
    const auto network=Params().GetChainType();
    if(network==ChainType::REGTEST) return true;
    if(network!=ChainType::MAIN || node.isInitialBlockDownload() || !node.getNetworkActive()) return false;
    const auto peers=node.executeRpc("getconnectioncount",UniValue(UniValue::VARR),"");
    return peers.isNum() && peers.getInt<int>()>0;
}
bool historicalStakeScript(const QString& script)
{
    // Native TryAsveruStake accepts historical P2PKH and P2PK only.
    static const QRegularExpression pattern(
        QStringLiteral("^(76a914[0-9a-f]{40}88ac|21(02|03)[0-9a-f]{64}ac|4104[0-9a-f]{128}ac)$"),
        QRegularExpression::CaseInsensitiveOption);
    return pattern.match(script).hasMatch();
}
bool hex(const QString& value, int exact=0)
{
    static const QRegularExpression pattern(QStringLiteral("^[0-9a-fA-F]+$"));
    return !value.isEmpty() && value.size()%2==0 &&
        (!exact || value.size()==exact) && pattern.match(value).hasMatch();
}
QString valueText(const UniValue& value)
{
    return QString::fromStdString(value.getValStr());
}
bool approved(QWidget* parent,const QString& title,const QString& body,const QString& details={})
{
    QMessageBox box(QMessageBox::Question,title,body,QMessageBox::Yes|QMessageBox::No,parent);
    box.setTextFormat(Qt::PlainText);
    box.setDefaultButton(QMessageBox::No);
    if(!details.isEmpty()) box.setDetailedText(details);
    return box.exec()==QMessageBox::Yes;
}
} // namespace

AsveruStakingPage::AsveruStakingPage(interfaces::Node& node,
    std::function<WalletModel*()> wallet,std::function<bool()> private_mode,QWidget* parent)
    : QWidget(parent),m_node(node),m_wallet(std::move(wallet)),m_private(std::move(private_mode))
{
    auto* layout=new QVBoxLayout(this);
    heading(layout,this,tr("Staking"));
    layout->addWidget(textLabel(this,tr("Native Asveru proof of stake. Select a mature historical-key output and explicitly attempt one eligible stake. A kernel miss is normal; no block or reward is guaranteed.")));
    auto* network=new QGroupBox(tr("Network status"),this);
    auto* form=new QFormLayout(network);
    m_status=textLabel(network,tr("Refresh to inspect readiness."));
    m_status->setObjectName("asveruStakingStatus");
    m_height=textLabel(network,tr("Unavailable"));
    form->addRow(tr("Status:"),m_status);
    form->addRow(tr("Block height:"),m_height);
    layout->addWidget(network);
    auto* candidate=new QGroupBox(tr("Mature staking candidates"),this);
    auto* candidate_layout=new QVBoxLayout(candidate);
    m_outputs=new QComboBox(candidate);
    m_outputs->setObjectName("asveruStakingOutputs");
    m_outputs->setSizeAdjustPolicy(QComboBox::AdjustToMinimumContentsLengthWithIcon);
    m_outputs->setMinimumContentsLength(24);
    candidate_layout->addWidget(m_outputs);
    candidate_layout->addWidget(textLabel(candidate,tr("Only confirmed, safe P2PK/P2PKH outputs are listed. The native node independently validates maturity, ownership, wallet unlock, kernel and canonical tip.")));
    m_refresh=new QPushButton(tr("Refresh eligible outputs"),candidate);
    m_attempt=new QPushButton(tr("Attempt one stake"),candidate);
    m_attempt->setObjectName("asveruStakeOnce");
    candidate_layout->addWidget(m_refresh);
    candidate_layout->addWidget(m_attempt);
    layout->addWidget(candidate);
    auto* result=new QGroupBox(tr("Last attempt in this wallet"),this);
    auto* result_layout=new QVBoxLayout(result);
    m_result=textLabel(result,tr("No attempt made."));
    m_result->setTextInteractionFlags(Qt::TextSelectableByMouse);
    result_layout->addWidget(m_result);
    layout->addWidget(result);
    layout->addWidget(textLabel(this,tr("Continuous automatic staking is an explicit startup option (-stakingwallet). Runtime start/stop and protected staking require separate native interface qualification; this page does not start a background worker.")));
    layout->addStretch();
    connect(m_refresh,&QPushButton::clicked,this,[this]{refresh();});
    connect(m_attempt,&QPushButton::clicked,this,[this]{attempt();});
    m_attempt->setEnabled(false);
}

void AsveruStakingPage::invalidate()
{
    m_outputs->clear();
    m_attempt->setEnabled(false);
    m_status->setText(tr("Refresh to inspect the selected wallet."));
    m_height->setText(tr("Unavailable"));
    m_result->setText(tr("No attempt made."));
}

void AsveruStakingPage::hideEvent(QHideEvent* event)
{
    invalidate();
    QWidget::hideEvent(event);
}

void AsveruStakingPage::refresh()
{
    m_outputs->clear();
    m_attempt->setEnabled(false);
    if(m_private()) {
        invalidate();
        m_status->setText(tr("Turn off privacy mode to inspect staking outputs."));
        return;
    }
    try {
        m_height->setText(QString::number(m_node.getNumBlocks()));
        auto* model=m_wallet();
        if(!localWallet(model) || !stakeNetworkReady(m_node)) {
            m_status->setText(tr("A synchronized local node and eligible local wallet are required."));
            return;
        }
        UniValue args(UniValue::VARR);
        args.push_back(Params().GetConsensus().asveru_stake_maturity);
        args.push_back(9999999);
        args.push_back(UniValue(UniValue::VARR));
        args.push_back(false);
        const auto outputs=m_node.executeRpc("listunspent",args,walletUri(*model));
        if(!outputs.isArray()) throw std::runtime_error("Invalid listunspent result");
        for(const auto& output:outputs.getValues()) {
            if(!output["safe"].isTrue() || !output["spendable"].isTrue() ||
               !output["scriptPubKey"].isStr() || !output["txid"].isStr() ||
               !output["vout"].isNum() || !output["amount"].isNum()) continue;
            const auto script=valueText(output["scriptPubKey"]);
            if(!historicalStakeScript(script)) continue;
            const auto txid=valueText(output["txid"]);
            const auto index=valueText(output["vout"]);
            m_outputs->addItem(tr("%1 ASVR · %2:%3 (%4 confirmations)")
                .arg(valueText(output["amount"]),txid.left(16),index,valueText(output["confirmations"])),
                QStringList{txid,index,model->getWalletName()});
        }
        m_status->setText(m_outputs->count()==0?tr("No eligible historical-key outputs found."):
            tr("%1 candidate outputs; native eligibility is checked at submission.").arg(m_outputs->count()));
        m_attempt->setEnabled(m_outputs->count()>0);
    } catch(...) {
        m_outputs->clear();
        m_attempt->setEnabled(false);
        m_status->setText(tr("Staking readiness unavailable. Check node and wallet status."));
    }
}

void AsveruStakingPage::attempt()
{
    if(m_private()) { invalidate(); return; }
    QPointer<WalletModel> selected(m_wallet());
    const auto output=m_outputs->currentData().toStringList();
    if(!selected || !localWallet(selected.data()) || output.size()!=3 ||
       output[2]!=selected->getWalletName()) { invalidate(); return; }
    if(!approved(this,tr("Confirm one stake attempt"),
        tr("Attempt one native stake using selected output %1:%2? If accepted, the output may be spent and its returned principal subject to maturity again.").arg(output[0],output[1]))) return;
    if(!selected || m_wallet()!=selected.data() || m_private()) { invalidate(); return; }
    m_attempt->setEnabled(false);
    try {
        if(!stakeNetworkReady(m_node)) throw std::runtime_error("Staking readiness changed");
        auto unlocked=selected->requestUnlock();
        if(!unlocked.isValid() || !selected || m_wallet()!=selected.data() || m_private()) {
            refresh();
            return;
        }
        bool index_ok=false;
        const auto index=output[1].toULongLong(&index_ok);
        const auto timestamp=QDateTime::currentSecsSinceEpoch() &
            ~static_cast<qint64>(Params().GetConsensus().asveru_stake_timestamp_mask);
        if(!stakeNetworkReady(m_node) || !index_ok || index>std::numeric_limits<uint32_t>::max() ||
           timestamp<=0 || timestamp>std::numeric_limits<uint32_t>::max())
            throw std::runtime_error("Invalid or stale stake request");
        UniValue args(UniValue::VARR);
        args.push_back(output[0].toStdString());
        args.push_back(static_cast<int64_t>(index));
        args.push_back(static_cast<int64_t>(timestamp));
        const auto result=m_node.executeRpc("generatestakeblock",args,walletUri(*selected.data()));
        if(!selected || m_wallet()!=selected.data() || m_private()) {invalidate();return;}
        if(result.isNull()) m_result->setText(tr("No kernel or accepted block in this attempt."));
        else if(result.isStr()) m_result->setText(tr("Native node accepted block: %1").arg(valueText(result)));
        else m_result->setText(tr("Unexpected result; reconcile the chain before another attempt."));
    } catch(...) {
        m_result->setText(tr("Attempt did not return an accepted block. Reconcile wallet and node status before retrying."));
    }
    refresh();
}

AsveruShieldPage::AsveruShieldPage(interfaces::Node& node,
    std::function<WalletModel*()> wallet,std::function<bool()> private_mode,QWidget* parent)
    : QWidget(parent),m_node(node),m_wallet(std::move(wallet)),m_private(std::move(private_mode))
{
    auto* layout=new QVBoxLayout(this);
    heading(layout,this,tr("Quantum Shield"));
    layout->addWidget(textLabel(this,tr("Protected receiving and payments are distinct from ordinary wallet holdings. Existing holdings are not automatically quantum-resistant.")));
    auto* network=new QGroupBox(tr("Network and provider status"),this);
    auto* form=new QFormLayout(network);
    m_status=textLabel(network,tr("Unavailable"));
    m_status->setObjectName("asveruShieldStatus");
    m_height=textLabel(network,tr("Unavailable"));
    m_notice=textLabel(network);
    form->addRow(tr("Status:"),m_status);
    form->addRow(tr("Current / activation height:"),m_height);
    form->addRow(m_notice);
    auto* refresh_button=new QPushButton(tr("Refresh status"),network);
    form->addRow(refresh_button);
    layout->addWidget(network);
    auto* receiving=new QGroupBox(tr("Protected receiving"),this);
    auto* receive_form=new QFormLayout(receiving);
    m_address=new QLineEdit(receiving);
    m_address->setReadOnly(true);
    m_address->setObjectName("asveruProtectedAddress");
    m_commitment=new QLineEdit(receiving);
    m_commitment->setReadOnly(true);
    receive_form->addRow(tr("Address:"),m_address);
    receive_form->addRow(tr("Commitment:"),m_commitment);
    receive_form->addRow(textLabel(receiving,tr("Creates a protected receiving record only after network readiness, encrypted wallet unlock and a successful fresh backup to a new destination.")));
    m_receive=new QPushButton(tr("Create address and back up wallet"),receiving);
    m_receive->setObjectName("asveruProtectedReceive");
    receive_form->addRow(m_receive);
    layout->addWidget(receiving);
    auto* spending=new QGroupBox(tr("Protected payments"),this);
    auto* spend_layout=new QVBoxLayout(spending);
    spend_layout->addWidget(textLabel(spending,tr("Advanced native payment: provide a prepared unsigned transaction and its protected commitment. Preview the exact outputs and total fee, then explicitly approve signing and broadcast. The node rejects changed approval or chain tip.")));
    m_spend=new QPushButton(tr("Preview protected payment"),spending);
    m_spend->setObjectName("asveruProtectedPayment");
    spend_layout->addWidget(m_spend);
    layout->addWidget(spending);
    layout->addStretch();
    connect(refresh_button,&QPushButton::clicked,this,[this]{refresh();});
    connect(m_receive,&QPushButton::clicked,this,[this]{receive();});
    connect(m_spend,&QPushButton::clicked,this,[this]{spend();});
    invalidate();
}

void AsveruShieldPage::invalidate()
{
    m_address->clear();
    m_commitment->clear();
    m_receive->setEnabled(false);
    m_spend->setEnabled(false);
    m_status->setText(tr("Refresh to inspect readiness."));
    m_height->setText(tr("Unavailable"));
    m_notice->clear();
}

void AsveruShieldPage::hideEvent(QHideEvent* event)
{
    invalidate();
    QWidget::hideEvent(event);
}

bool AsveruShieldPage::ready(bool spending)
{
    auto* model=m_wallet();
    if(!m_node.context() || m_private() || !localWallet(model) || !model->wallet().isCrypted() ||
       m_node.shutdownRequested() || m_node.isLoadingBlocks() || m_node.isInitialBlockDownload() ||
       !Params().GetConsensus().QuantumShieldActiveAt(m_node.getNumBlocks())) return false;
    const auto status=m_node.executeRpc("getquantumshieldinfo",UniValue(UniValue::VARR),"");
    return status["candidate_modules_built"].isTrue() &&
        status["consensus_integrated"].isTrue() && status["active"].isTrue() &&
        status["wallet_rpc_built"].isTrue() && status["provider_available"].isTrue() &&
        status[spending?"protected_spending_enabled":"protected_receiving_enabled"].isTrue();
}

void AsveruShieldPage::refresh()
{
    m_receive->setEnabled(false);
    m_spend->setEnabled(false);
    if(m_private()) {
        invalidate();
        m_status->setText(tr("Turn off privacy mode to use protected wallet actions."));
        return;
    }
    if(!m_node.context()) {
        invalidate();
        m_status->setText(tr("A local native node is required for protected wallet actions."));
        return;
    }
    try {
        const auto& consensus=Params().GetConsensus();
        const auto height=m_node.getNumBlocks();
        const int activation=consensus.quantumshield_activation_height;
        m_height->setText(tr("%1 / %2").arg(height)
            .arg(activation==std::numeric_limits<int>::max()?tr("Not scheduled"):QString::number(activation)));
        const auto status=m_node.executeRpc("getquantumshieldinfo",UniValue(UniValue::VARR),"");
        const bool active=consensus.QuantumShieldActiveAt(height);
        const bool integrated=status["consensus_integrated"].isTrue();
        const bool provider=status["provider_available"].isTrue();
        m_status->setText(tr("Activation reached: %1 · Native integration: %2 · Provider: %3")
            .arg(active?tr("Yes"):tr("No"),integrated?tr("Reported integrated by node"):tr("Not reported ready"),provider?tr("Available"):tr("Unavailable")));
        m_notice->setText(status["notice"].isStr()?valueText(status["notice"]):tr("Node readiness is required."));
        const bool receiving=ready(false), spending=ready(true);
        m_receive->setEnabled(receiving);
        m_spend->setEnabled(spending);
        if(!receiving) {m_address->clear();m_commitment->clear();}
    } catch(...) {
        invalidate();
        m_status->setText(tr("Quantum Shield readiness unavailable; protected actions disabled."));
    }
}

void AsveruShieldPage::receive()
{
    QPointer<WalletModel> selected(m_wallet());
    if(!selected) return;
    try {
        if(!ready(false)) {refresh();return;}
        const auto path=QFileDialog::getSaveFileName(this,tr("Save a fresh encrypted wallet backup"),QString{},tr("Wallet backup (*.dat);;All files (*)"));
        if(path.isEmpty()) return;
        if(QFileInfo::exists(path)) {
            QMessageBox::warning(this,tr("Backup destination"),tr("Choose a new file. Existing backups will not be overwritten."));
            return;
        }
        if(!selected || m_wallet()!=selected.data() || !ready(false)) {invalidate();return;}
        auto unlocked=selected->requestUnlock();
        if(!unlocked.isValid() || !selected || m_wallet()!=selected.data() || !ready(false)) {refresh();return;}
        UniValue args(UniValue::VARR);args.push_back(path.toStdString());
        const auto result=m_node.executeRpc("getquantumshieldaddress",args,walletUri(*selected.data()));
        if(!selected || m_wallet()!=selected.data() || m_private()) {invalidate();return;}
        if(!result["address"].isStr() || !result["commitment"].isStr()) throw std::runtime_error("Invalid protected address reply");
        m_address->setText(valueText(result["address"]));
        m_commitment->setText(valueText(result["commitment"]));
        m_notice->setText(tr("Native node returned a protected receiving address and fresh backup."));
    } catch(...) {
        m_address->clear();m_commitment->clear();
        QMessageBox::warning(this,tr("Protected receiving"),tr("No protected receiving address was returned. Check wallet, activation and backup destination."));
        refresh();
    }
}

void AsveruShieldPage::spend()
{
    QPointer<WalletModel> selected(m_wallet());
    if(!selected) return;
    try {
        if(!ready(true)) {refresh();return;}
        bool ok=false;
        const auto raw=QInputDialog::getMultiLineText(this,tr("Unsigned protected transaction"),
            tr("Paste the exact prepared unsigned transaction hex."),QString{},&ok).trimmed();
        if(!ok) return;
        if(!hex(raw) || raw.size()>200000) {QMessageBox::warning(this,tr("Protected payment"),tr("Invalid or excessive unsigned transaction hex."));return;}
        const auto commitment=QInputDialog::getText(this,tr("Protected commitment"),
            tr("Enter the 64-hex-digit protected key commitment."),QLineEdit::Normal,m_commitment->text(),&ok).trimmed();
        if(!ok) return;
        if(!hex(commitment,64)) {QMessageBox::warning(this,tr("Protected payment"),tr("Invalid protected key commitment."));return;}
        if(!selected || m_wallet()!=selected.data() || !ready(true)) {invalidate();return;}
        const auto uri=walletUri(*selected.data());
        UniValue decode_args(UniValue::VARR);decode_args.push_back(raw.toStdString());
        const auto decoded=m_node.executeRpc("decoderawtransaction",decode_args,"");
        const auto& outputs=decoded["vout"];
        if(!outputs.isArray() || outputs.size()==0 || outputs.size()>16) throw std::runtime_error("Output list cannot be safely shown in GUI");
        QStringList summary;
        for(const auto& output:outputs.getValues()) {
            if(!output["value"].isNum()) throw std::runtime_error("Invalid decoded output");
            const auto& script=output["scriptPubKey"];
            const auto target=script["address"].isStr()?valueText(script["address"]):
                script["hex"].isStr()?tr("Script %1").arg(valueText(script["hex"])):QString{};
            if(target.isEmpty()) throw std::runtime_error("Unknown output");
            summary << tr("%1 ASVR → %2").arg(valueText(output["value"]),target);
        }
        UniValue args(UniValue::VARR);args.push_back(raw.toStdString());args.push_back(commitment.toStdString());
        UniValue preview;
        {
            auto unlocked=selected->requestUnlock();
            if(!unlocked.isValid() || !selected || m_wallet()!=selected.data() || !ready(true) || walletUri(*selected.data())!=uri) {refresh();return;}
            preview=m_node.executeRpc("previewquantumshieldspend",args,uri);
        } // Relock a temporarily unlocked wallet before waiting for approval.

        if(!preview["approval"].isStr() || !preview["tip"].isStr() || !preview["fee"].isNum())
            throw std::runtime_error("Invalid native approval");
        const auto message=tr("Approve signing and broadcast of this exact protected transaction?\n\nOutputs:\n%1\n\nExact maximum total fee: %2 ASVR\n\nApproval and active tip will be revalidated by the node.")
            .arg(summary.join(QStringLiteral("\n")),valueText(preview["fee"]));
        if(!approved(this,tr("Approve protected payment"),message,QString::fromStdString(decoded.write(2)))) return;
        if(!selected || m_wallet()!=selected.data() || !ready(true) || walletUri(*selected.data())!=uri) {invalidate();return;}
        auto unlocked=selected->requestUnlock();
        if(!unlocked.isValid() || !selected || m_wallet()!=selected.data() || !ready(true) || walletUri(*selected.data())!=uri) {refresh();return;}
        args.push_back(preview["approval"]);
        args.push_back(preview["tip"]);
        args.push_back(preview["fee"]);
        const auto result=m_node.executeRpc("submitquantumshieldspend",args,uri);
        if(!result.isStr()) throw std::runtime_error("No accepted transaction ID returned");
        QMessageBox::information(this,tr("Protected payment"),tr("Native node accepted transaction: %1").arg(valueText(result)));
    } catch(...) {
        QMessageBox::warning(this,tr("Protected payment"),tr("No accepted transaction ID was returned. Reconcile wallet and mempool before retrying; obtain a fresh preview if approval or tip changed."));
    }
    refresh();
}
