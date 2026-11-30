// SPDX-License-Identifier: MIT
#ifndef AURZOLA_QT_CPU_MINING_DIALOG_H
#define AURZOLA_QT_CPU_MINING_DIALOG_H
#include <QDialog>
#include <functional>
#include <memory>
class WalletModel;
class QLabel;
class QPushButton;
class QSpinBox;
namespace node { class CpuMiningSession; }
namespace interfaces { class Node; }

class CpuMiningDialog final : public QDialog
{
    Q_OBJECT
public:
    CpuMiningDialog(interfaces::Node& node, std::function<WalletModel*()> wallet, QWidget* parent);
    ~CpuMiningDialog() override;
    void requestStop();
private:
    void startMining();
    void refresh();
    interfaces::Node& m_node;
    std::function<WalletModel*()> m_wallet;
    std::unique_ptr<node::CpuMiningSession> m_session;
    bool m_close_on_stop{false};
    QLabel* m_status;
    QLabel* m_stats;
    QPushButton* m_start;
    QPushButton* m_stop;
    QSpinBox* m_threads;
};
#endif
