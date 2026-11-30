// SPDX-License-Identifier: MIT
#include <qt/cpuminingdialog.h>
#include <qt/walletmodel.h>
#include <addresstype.h>
#include <chainparams.h>
#include <interfaces/node.h>
#include <node/cpu_mining.h>
#include <util/chaintype.h>
#include <QFormLayout>
#include <QLabel>
#include <QPushButton>
#include <QSpinBox>
#include <QTimer>
#include <QVBoxLayout>
#include <algorithm>
#include <exception>
#include <thread>
#include <utility>

CpuMiningDialog::CpuMiningDialog(interfaces::Node& node,std::function<WalletModel*()> wallet,QWidget* parent)
    : QDialog(parent),m_node(node),m_wallet(std::move(wallet))
{
    setWindowTitle(tr("Aurzola CPU Mining"));
    setModal(false);
    auto* layout=new QVBoxLayout(this);
    auto* note=new QLabel(tr("Experimental regtest mining only. Mining uses electricity and generates heat. Rewards are not guaranteed. Mining is off until you choose Start."),this);
    note->setWordWrap(true);
    layout->addWidget(note);
    auto* form=new QFormLayout;
    m_threads=new QSpinBox(this);
    const auto cpus=std::max(1u,std::thread::hardware_concurrency());
    m_threads->setRange(1,static_cast<int>(std::min(16u,cpus)));
    m_threads->setValue(static_cast<int>(std::max(1u,std::min(4u,cpus/4))));
    form->addRow(tr("CPU workers:"),m_threads);
    m_status=new QLabel(tr("Stopped"),this);
    m_status->setObjectName("cpuMiningStatus");
    form->addRow(tr("Status:"),m_status);
    m_stats=new QLabel(this);
    form->addRow(tr("Mining statistics:"),m_stats);
    layout->addLayout(form);
    m_start=new QPushButton(tr("Start Mining"),this);
    m_stop=new QPushButton(tr("Stop Mining"),this);
    m_start->setObjectName("cpuMiningStart");
    m_stop->setObjectName("cpuMiningStop");
    layout->addWidget(m_start);
    layout->addWidget(m_stop);
    connect(m_start,&QPushButton::clicked,this,&CpuMiningDialog::startMining);
    connect(m_stop,&QPushButton::clicked,this,[this]{
        if (!m_session) return;
        m_close_on_stop=true;
        requestStop();
    });
    connect(this,&QDialog::finished,this,[this]{requestStop();});
    auto* timer=new QTimer(this);
    connect(timer,&QTimer::timeout,this,&CpuMiningDialog::refresh);
    timer->start(250);
    refresh();
}
CpuMiningDialog::~CpuMiningDialog()=default;

void CpuMiningDialog::startMining()
{
    if(m_session) return;
    m_close_on_stop=false;
    try {
        auto* model=m_wallet();
        if(!model || !m_node.context() || m_node.shutdownRequested() ||
            Params().GetChainType()!=ChainType::REGTEST ||
            model->wallet().privateKeysDisabled() || model->wallet().hasExternalSigner()) {
            m_status->setText(tr("Mining unavailable for this network or wallet."));
            return;
        }
        auto destination=model->wallet().getNewDestination(model->wallet().getDefaultAddressType(),"CPU mining reward");
        if(!destination) {
            m_status->setText(tr("Cannot create a reward address. Check your wallet."));
            return;
        }
        m_session=std::make_unique<node::CpuMiningSession>(*m_node.context(),
            GetScriptForDestination(*destination),static_cast<unsigned>(m_threads->value()));
        m_status->setText(tr("Preparing mining dataset..."));
    } catch(const std::exception&) {
        m_status->setText(tr("Unable to start mining safely."));
    }
    refresh();
}
void CpuMiningDialog::requestStop()
{
    if(!m_session) return;
    try {
        m_session->requestStop();
        m_status->setText(tr("Stopping safely..."));
    } catch(const std::exception&) {
        // A failure to allocate a stop thread must not leave mining running.
        m_session.reset();
        m_status->setText(tr("Stopped"));
    }
    refresh();
}
void CpuMiningDialog::refresh()
{
    if(m_session) {
        auto status=m_session->status();
        if(status.stopping && !status.finished) m_status->setText(tr("Stopping safely..."));
        else if(status.state=="Preparing") m_status->setText(tr("Preparing mining dataset..."));
        else if(status.state=="Mining") m_status->setText(tr("Mining"));
        else if(status.state=="Waiting") m_status->setText(tr("Waiting for eligible work"));
        else if(status.state=="Mining error") m_status->setText(tr("Mining stopped due to an error."));
        else m_status->setText(tr("Stopped"));
        m_stats->setText(tr("%1 | %2 H/s | %3 accepted blocks")
            .arg(QString::fromStdString(status.algorithm))
            .arg(status.hashes_per_second,0,'f',1)
            .arg(static_cast<qulonglong>(status.accepted)));
        if(status.finished) {
            // Keep an unexpected mining error visible instead of dismissing it.
            if(status.state=="Mining error") m_close_on_stop=false;
            m_session.reset();
        }
    }
    const bool active=bool(m_session);
    const bool ready=!active && m_node.context() && !m_node.shutdownRequested() &&
        Params().GetChainType()==ChainType::REGTEST && m_wallet();
    m_start->setEnabled(ready);
    m_threads->setEnabled(!active);
    m_stop->setEnabled(active && !m_close_on_stop);
    if (!active && m_close_on_stop) {
        m_close_on_stop=false;
        close();
    }
}
