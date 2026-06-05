import CryptoJS from 'crypto-js';

const ENCRYPTION_KEY = process.env.REACT_APP_ENCRYPTION_KEY || 'default-encryption-key';

export const encryptionService = {
  /**
   * Encrypt a message
   * @param {string} message - The message to encrypt
   * @returns {string} - Encrypted message (base64)
   */
  encrypt: (message) => {
    try {
      const encrypted = CryptoJS.AES.encrypt(message, ENCRYPTION_KEY).toString();
      return encrypted;
    } catch (error) {
      console.error('Encryption error:', error);
      throw new Error('Failed to encrypt message');
    }
  },

  /**
   * Decrypt a message
   * @param {string} encryptedMessage - The encrypted message
   * @returns {string} - Decrypted message
   */
  decrypt: (encryptedMessage) => {
    try {
      const decrypted = CryptoJS.AES.decrypt(encryptedMessage, ENCRYPTION_KEY).toString(
        CryptoJS.enc.Utf8
      );
      return decrypted;
    } catch (error) {
      console.error('Decryption error:', error);
      throw new Error('Failed to decrypt message');
    }
  },

  /**
   * Generate a session key (simple)
   * @returns {string} - Session key
   */
  generateSessionKey: () => {
    return CryptoJS.lib.WordArray.random(16).toString();
  },
};

export default encryptionService;
