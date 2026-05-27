import i18n from 'i18next';
import LanguageDetector from 'i18next-browser-languagedetector';
import { initReactI18next } from 'react-i18next';

import en from './en.json';
import hi from './hi.json';

i18n
  .use(LanguageDetector)
  .use(initReactI18next)
  .init({
    fallbackLng: 'hi',
    supportedLngs: ['hi', 'en'],
    resources: { hi: { translation: hi }, en: { translation: en } },
    interpolation: { escapeValue: false },
    detection: {
      order: ['localStorage', 'navigator'],
      lookupLocalStorage: 'govtask:lang',
      caches: ['localStorage'],
    },
  });

export default i18n;
