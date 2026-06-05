import React, { useEffect, useState } from 'react';
import { Layout, List, Input, Button, Avatar, Card, Empty, Spin, message } from 'antd';
import { SendOutlined, SearchOutlined, LogoutOutlined } from '@ant-design/icons';
import { useAuthStore, useChatStore } from '../store';
import { useNavigate } from 'react-router-dom';
import { messagesAPI, usersAPI } from '../services/api';
import encryptionService from '../services/encryption';
import '../styles/ChatPage.css';

const { Header, Sider, Content } = Layout;

const ChatPage = () => {
  const navigate = useNavigate();
  const { user, logout } = useAuthStore();
  const {
    contacts,
    selectedContact,
    messages,
    loadContacts,
    setSelectedContact,
    loadConversation,
    addMessage,
  } = useChatStore();

  const [messageText, setMessageText] = useState('');
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState([]);
  const [showSearch, setShowSearch] = useState(false);
  const [loadingMessages, setLoadingMessages] = useState(false);

  // Load contacts on mount
  useEffect(() => {
    loadContacts();
  }, [loadContacts]);

  // Load conversation when contact is selected
  useEffect(() => {
    if (selectedContact) {
      setLoadingMessages(true);
      loadConversation(selectedContact).finally(() => setLoadingMessages(false));
    }
  }, [selectedContact, loadConversation]);

  // Handle search
  const handleSearch = async (query) => {
    setSearchQuery(query);
    if (query.trim()) {
      try {
        const results = await usersAPI.searchUsers(query);
        setSearchResults(results);
      } catch (error) {
        console.error('Search failed:', error);
      }
    } else {
      setSearchResults([]);
    }
  };

  // Handle sending message
  const handleSendMessage = async () => {
    if (!messageText.trim() || !selectedContact) {
      message.warning('Please select a contact and enter a message');
      return;
    }

    try {
      const encryptedContent = encryptionService.encrypt(messageText);

      const response = await messagesAPI.sendMessage({
        content: encryptedContent,
        receiver_id: selectedContact,
        is_encrypted: true,
      });

      // Add to local state
      addMessage(selectedContact, {
        ...response.data,
        content: messageText, // Show decrypted in UI
      });

      setMessageText('');
      message.success('Message sent!');
    } catch (error) {
      console.error('Failed to send message:', error);
      message.error('Failed to send message');
    }
  };

  // Handle logout
  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  // Handle add contact from search
  const handleAddContact = async (userId) => {
    try {
      await usersAPI.addContact(userId);
      message.success('Contact added!');
      await loadContacts();
      setShowSearch(false);
      setSearchQuery('');
      setSearchResults([]);
    } catch (error) {
      message.error('Failed to add contact');
    }
  };

  // Get selected contact info
  const selectedContactInfo = contacts.find((c) => c.id === selectedContact);

  return (
    <Layout style={{ height: '100vh' }}>
      {/* Header */}
      <Header className="chat-header">
        <div className="header-content">
          <h2>Bolo Chat</h2>
          <div className="header-actions">
            <span className="user-name">{user?.full_name || user?.username}</span>
            <Button
              type="text"
              icon={<LogoutOutlined />}
              onClick={handleLogout}
            >
              Logout
            </Button>
          </div>
        </div>
      </Header>

      <Layout>
        {/* Sidebar - Contacts List */}
        <Sider width={300} className="chat-sider">
          <div className="sider-content">
            <div className="search-section">
              <Input
                placeholder="Search contacts or users..."
                prefix={<SearchOutlined />}
                value={showSearch ? searchQuery : ''}
                onChange={(e) => handleSearch(e.target.value)}
                onFocus={() => setShowSearch(true)}
              />
            </div>

            {/* Search Results */}
            {showSearch && searchResults.length > 0 && (
              <Card size="small" className="search-results">
                <List
                  dataSource={searchResults}
                  renderItem={(user) => (
                    <List.Item
                      className="search-result-item"
                      actions={[
                        <Button
                          size="small"
                          type="primary"
                          onClick={() => handleAddContact(user.id)}
                        >
                          Add
                        </Button>,
                      ]}
                    >
                      <List.Item.Meta
                        avatar={<Avatar>{user.username.charAt(0)}</Avatar>}
                        title={user.full_name || user.username}
                        description={`@${user.username}`}
                      />
                    </List.Item>
                  )}
                />
              </Card>
            )}

            {/* Contacts List */}
            <div className="contacts-list">
              {contacts.length > 0 ? (
                <List
                  dataSource={contacts}
                  renderItem={(contact) => (
                    <List.Item
                      className={`contact-item ${
                        selectedContact === contact.id ? 'active' : ''
                      }`}
                      onClick={() => setSelectedContact(contact.id)}
                    >
                      <List.Item.Meta
                        avatar={<Avatar>{contact.username.charAt(0)}</Avatar>}
                        title={contact.full_name || contact.username}
                        description={`@${contact.username}`}
                      />
                    </List.Item>
                  )}
                />
              ) : (
                <Empty description="No contacts" />
              )}
            </div>
          </div>
        </Sider>

        {/* Main Content - Chat Area */}
        <Content className="chat-content">
          {selectedContact ? (
            <div className="chat-container">
              {/* Chat Header */}
              <div className="chat-header-info">
                {selectedContactInfo && (
                  <>
                    <Avatar>{selectedContactInfo.username.charAt(0)}</Avatar>
                    <div className="contact-header-info">
                      <h3>{selectedContactInfo.full_name || selectedContactInfo.username}</h3>
                      <p>@{selectedContactInfo.username}</p>
                    </div>
                  </>
                )}
              </div>

              {/* Messages */}
              <Spin spinning={loadingMessages}>
                <div className="messages-container">
                  {messages.length > 0 ? (
                    messages.map((message) => (
                      <div
                        key={message.id}
                        className={`message ${
                          message.sender_id === user?.id ? 'sent' : 'received'
                        }`}
                      >
                        <div className="message-bubble">
                          <p>{message.content}</p>
                          <span className="message-time">
                            {new Date(message.created_at).toLocaleTimeString()}
                          </span>
                        </div>
                      </div>
                    ))
                  ) : (
                    <Empty description="No messages yet" />
                  )}
                </div>
              </Spin>

              {/* Message Input */}
              <div className="message-input-container">
                <Input.TextArea
                  placeholder="Type a message..."
                  rows={2}
                  value={messageText}
                  onChange={(e) => setMessageText(e.target.value)}
                  onPressEnter={(e) => {
                    if (e.ctrlKey || e.metaKey) {
                      handleSendMessage();
                    }
                  }}
                />
                <Button
                  type="primary"
                  icon={<SendOutlined />}
                  onClick={handleSendMessage}
                  className="send-button"
                >
                  Send
                </Button>
              </div>
            </div>
          ) : (
            <div className="empty-chat">
              <Empty
                description="Select a contact to start chatting"
                style={{ marginTop: '100px' }}
              />
            </div>
          )}
        </Content>
      </Layout>
    </Layout>
  );
};

export default ChatPage;
