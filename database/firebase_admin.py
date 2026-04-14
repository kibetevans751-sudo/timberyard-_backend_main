"""
Firebase Admin SDK Integration
"""
import firebase_admin
from firebase_admin import credentials, auth, db, storage
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


class FirebaseAdmin:
    """
    Firebase Admin SDK helper
    """
    _initialized = False
    
    @classmethod
    def initialize(cls):
        """
        Initialize Firebase Admin SDK
        """
        if not cls._initialized:
            try:
                cred_path = settings.FIREBASE_ADMIN_CREDENTIALS
                if cred_path:
                    cred = credentials.Certificate(cred_path)
                    firebase_admin.initialize_app(cred, {
                        'databaseURL': settings.FIREBASE_CONFIG.get('databaseURL'),
                        'storageBucket': settings.FIREBASE_CONFIG.get('storageBucket')
                    })
                    cls._initialized = True
                    logger.info("Firebase Admin initialized successfully")
                else:
                    logger.warning("Firebase credentials not configured")
            except Exception as e:
                logger.error(f"Firebase initialization failed: {str(e)}")
    
    @staticmethod
    def verify_token(id_token):
        """
        Verify Firebase ID token
        """
        try:
            decoded_token = auth.verify_id_token(id_token)
            return decoded_token
        except Exception as e:
            logger.error(f"Token verification failed: {str(e)}")
            return None
    
    @staticmethod
    def get_user(uid):
        """
        Get user by UID
        """
        try:
            user = auth.get_user(uid)
            return user
        except Exception as e:
            logger.error(f"Get user failed: {str(e)}")
            return None
    
    @staticmethod
    def send_notification(token, title, body, data=None):
        """
        Send push notification via FCM
        """
        try:
            from firebase_admin import messaging
            
            message = messaging.Message(
                notification=messaging.Notification(
                    title=title,
                    body=body
                ),
                data=data or {},
                token=token
            )
            
            response = messaging.send(message)
            logger.info(f"Notification sent: {response}")
            return True
        except Exception as e:
            logger.error(f"Send notification failed: {str(e)}")
            return False


# Initialize Firebase on module load
FirebaseAdmin.initialize()
