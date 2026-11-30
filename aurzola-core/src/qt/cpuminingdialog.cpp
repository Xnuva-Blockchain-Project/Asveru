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

CpuMiningPage::CpuMiningPage(interfaces::Node& node,std::function<WalletModel*()> wallet,QWidget* parent)
    : QWidget(parent),m_node(node),m_wallet(std::move(wallet))
{
    auto* layout=new QVBoxLayout(this);
    auto* title=new QLabel(tr("CPU Mining"),this);
    auto font=title->font();
    font.setBold(true);
    if (font.pointSize()>0) font.setPointSize(font.pointSize()+3);
    title->setFont(font);
    layout->addWidget(title);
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
    m_reward_wallet=new QLabel(this);
    m_reward_wallet->setTextFormat(Qt::PlainText);
    form->addRow(tr("Reward wallet:"),m_reward_wallet);
    m_algorithm=new QLabel(tr("Automatic"),this);
    form->addRow(tr("Algorithm:"),m_algorithm);
    m_hashrate=new QLabel(tr("0.0 H/s"),this);
    form->addRow(tr("Hash rate:"),m_hashrate);
    m_blocks=new QLabel(QStringLiteral("0"),this);
    form->addRow(tr("Accepted blocks:"),m_blocks);
    layout->addLayout(form);
    m_start=new QPushButton(tr("Start Mining"),this);
    m_stop=new QPushButton(tr("Stop Mining"),this);
    m_start->setObjectName("cpuMiningStart");
    m_stop->setObjectName("cpuMiningStop");
    layout->addWidget(m_start);
    layout->addWidget(m_stop);
    connect(m_start,&QPushButton::clicked,this,&CpuMiningPage::startMining);
    connect(m_stop,&QPushButton::clicked,this,&CpuMiningPage::requestStop);
    layout->addStretch();
    auto* timer=new QTimer(this);
    connect(timer,&QTimer::timeout,this,&CpuMiningPage::refresh);
    timer->start(250);
    refresh();
}
CpuMiningPage::~CpuMiningPage()=default;

void CpuMiningPage::startMining()
{
    if(m_session) return;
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
        m_reward_wallet_name=model->getDisplayName();
        m_session=std::make_unique<node::CpuMiningSession>(*m_node.context(),
            GetScriptForDestination(*destination),static_cast<unsigned>(m_threads->value()));
        m_status->setText(tr("Preparing mining dataset..."));
    } catch(const std::exception&) {
        m_status->setText(tr("Unable to start mining safely."));
    }
    refresh();
}
void CpuMiningPage::requestStop()
{
    if(!m_session) return;
    try {
        m_session->requestStop();
        m_status->setText(tr("Stopping safely..."));
    } catch(const std::exception&) {
        // A failure to allocate a stop thread must not leave mining running.
        m_session.reset();
        m_status->setText(tr("Stopped"));
        m_hashrate->setText(tr("0.0 H/s"));
    }
    refresh();
}
void CpuMiningPage::refresh()
{
    bool stopping=false;
    if(m_session) {
        auto status=m_session->status();
        stopping=status.stopping;
        if(stopping && !status.finished) m_status->setText(tr("Stopping safely..."));
        else if(status.state=="Preparing") m_status->setText(tr("Preparing mining dataset..."));
        else if(status.state=="Mining") m_status->setText(tr("Mining"));
        else if(status.state=="Waiting") m_status->setText(tr("Waiting for eligible work"));
        else if(status.state=="Mining error") m_status->setText(tr("Mining stopped due to an error."));
        else m_status->setText(tr("Stopped"));
        m_algorithm->setText(status.algorithm.empty()?tr("Automatic"):QString::fromStdString(status.algorithm));
        m_hashrate->setText(tr("%1 H/s").arg(status.finished?0.0:status.hashes_per_second,0,'f',1));
        m_blocks->setText(QString::number(static_cast<qulonglong>(status.accepted)));
        if(status.finished) m_session.reset();
    }
    const bool active=bool(m_session);
    const bool node_ready=m_node.context() && !m_node.shutdownRequested();
    auto* wallet=node_ready?m_wallet():nullptr;
    m_reward_wallet->setText(active?m_reward_wallet_name:(wallet?wallet->getDisplayName():tr("No wallet loaded")));
    const bool ready=!active && wallet && Params().GetChainType()==ChainType::REGTEST;
    m_start->setEnabled(ready);
    m_threads->setEnabled(!active);
    m_stop->setEnabled(active && !stopping);
    Q_EMIT activityChanged(active,active && stopping);
}
