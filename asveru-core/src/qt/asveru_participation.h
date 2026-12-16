// SPDX-License-Identifier: MIT
#ifndef ASVERU_QT_PARTICIPATION_H
#define ASVERU_QT_PARTICIPATION_H

#include <QWidget>
#include <functional>

class QComboBox;
class QHideEvent;
class QLabel;
class QLineEdit;
class QPushButton;
class WalletModel;
namespace interfaces { class Node; }

class AsveruStakingPage final : public QWidget
{
    Q_OBJECT
public:
    AsveruStakingPage(interfaces::Node& node, std::function<WalletModel*()> wallet,
        std::function<bool()> private_mode, QWidget* parent=nullptr);
    void refresh();
    void invalidate();
protected:
    void hideEvent(QHideEvent* event) override;
private:
    void attempt();
    interfaces::Node& m_node;
    std::function<WalletModel*()> m_wallet;
    std::function<bool()> m_private;
    QLabel* m_status{};
    QLabel* m_height{};
    QLabel* m_result{};
    QComboBox* m_outputs{};
    QPushButton* m_refresh{};
    QPushButton* m_attempt{};
};

class AsveruShieldPage final : public QWidget
{
    Q_OBJECT
public:
    AsveruShieldPage(interfaces::Node& node, std::function<WalletModel*()> wallet,
        std::function<bool()> private_mode, QWidget* parent=nullptr);
    void refresh();
    void invalidate();
protected:
    void hideEvent(QHideEvent* event) override;
private:
    bool ready(bool spending);
    void receive();
    void spend();
    interfaces::Node& m_node;
    std::function<WalletModel*()> m_wallet;
    std::function<bool()> m_private;
    QLabel* m_status{};
    QLabel* m_height{};
    QLabel* m_notice{};
    QLineEdit* m_address{};
    QLineEdit* m_commitment{};
    QPushButton* m_receive{};
    QPushButton* m_spend{};
};
#endif
