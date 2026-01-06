import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { useTranslation } from 'react-i18next';
import ChatInterface from './components/ChatInterface';
import './App.css';

function App() {
  const { t, i18n } = useTranslation();
  const [isIndexed, setIsIndexed] = useState(false);
  const [isIndexing, setIsIndexing] = useState(false);
  const [stats, setStats] = useState(null);
  const [error, setError] = useState(null);

  const toggleLanguage = () => {
    const newLang = i18n.language === 'en' ? 'zh' : 'en';
    i18n.changeLanguage(newLang);
    localStorage.setItem('language', newLang);
  };

  useEffect(() => {
    // Load saved language preference
    const savedLang = localStorage.getItem('language');
    if (savedLang) {
      i18n.changeLanguage(savedLang);
    }
    checkIndexStatus();
  }, []);

  const checkIndexStatus = async () => {
    try {
      const response = await axios.get('/api/stats');
      setStats(response.data);
      setIsIndexed(response.data.is_indexed);
    } catch (err) {
      console.error('Failed to check index status:', err);
      setError(t('errorBackendConnection'));
    }
  };

  const handleIndexDocuments = async () => {
    setIsIndexing(true);
    setError(null);

    try {
      const response = await axios.post('/api/index-documents');

      if (response.data.success) {
        setIsIndexed(true);
        setStats({
          is_indexed: true,
          documents_count: response.data.documents_count
        });
        alert(t('successIndexed', { count: response.data.documents_count }));
      } else {
        setError(response.data.message);
      }
    } catch (err) {
      console.error('Indexing failed:', err);
      setError(err.response?.data?.detail || t('errorIndexing'));
    } finally {
      setIsIndexing(false);
    }
  };

  return (
    <div className="app">
      <header className="app-header">
        <div className="header-top">
          <div className="title-section">
            <h1>{t('appTitle')}</h1>
            <p className="subtitle">{t('appSubtitle')}</p>
          </div>
          <button onClick={toggleLanguage} className="language-switcher">
            {i18n.language === 'en' ? '中文' : 'English'}
          </button>
        </div>

        <div className="status-bar">
          {stats && (
            <div className="status-info">
              <span className={`status-indicator ${isIndexed ? 'indexed' : 'not-indexed'}`}>
                {isIndexed ? `✓ ${t('indexed')}` : `○ ${t('notIndexed')}`}
              </span>
              {isIndexed && (
                <span className="doc-count">
                  {t('documentsCount', { count: stats.documents_count })}
                </span>
              )}
            </div>
          )}

          <button
            onClick={handleIndexDocuments}
            disabled={isIndexing}
            className="index-button"
          >
            {isIndexing ? t('indexing') : (isIndexed ? t('reindexButton') : t('indexButton'))}
          </button>
        </div>

        {error && (
          <div className="error-message">
            {error}
          </div>
        )}
      </header>

      <main className="app-main">
        {isIndexed ? (
          <ChatInterface />
        ) : (
          <div className="setup-message">
            <div className="setup-card">
              <h2>{t('welcomeTitle')}</h2>
              <p>{t('welcomeSubtitle')}</p>

              <ol className="setup-steps">
                <li>{t('setupStep1')}</li>
                <li>{t('setupStep2')}</li>
                <li>{t('setupStep3')}</li>
                <li>{t('setupStep4')}</li>
              </ol>

              {!error && (
                <button
                  onClick={handleIndexDocuments}
                  disabled={isIndexing}
                  className="index-button-large"
                >
                  {isIndexing ? (
                    <>
                      <span className="spinner"></span>
                      {t('indexingInProgress')}
                    </>
                  ) : (
                    t('startIndexing')
                  )}
                </button>
              )}
            </div>
          </div>
        )}
      </main>

      <footer className="app-footer">
        <p>{t('footerText')}</p>
      </footer>
    </div>
  );
}

export default App;
