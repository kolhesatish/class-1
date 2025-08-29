import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  TouchableOpacity,
  ScrollView,
  SafeAreaView,
  Alert,
  Dimensions,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import * as Speech from 'expo-speech';
import { StatusBar } from 'expo-status-bar';
import Constants from 'expo-constants';

const { width, height } = Dimensions.get('window');

interface Language {
  code: string;
  name: string;
  flag: string;
}

const languages: Language[] = [
  { code: 'en', name: 'English', flag: '🇺🇸' },
  { code: 'mr', name: 'मराठी', flag: '🇮🇳' },
];

export default function Index() {
  const [currentLanguage, setCurrentLanguage] = useState<string>('en');
  const [isListening, setIsListening] = useState<boolean>(false);
  
  const speak = (text: string, language: string = 'en') => {
    const speechOptions = {
      language: language === 'mr' ? 'hi-IN' : 'en-US',
      pitch: 1.2,
      rate: 0.8,
    };
    Speech.speak(text, speechOptions);
  };

  const handleVoiceAssistant = () => {
    setIsListening(true);
    const greeting = currentLanguage === 'en' 
      ? 'Hello! I am your learning friend. Ask me about letters, numbers, or shapes!'
      : 'नमस्कार! मी तुमचा शिकण्याचा मित्र आहे. मला अक्षरे, संख्या किंवा आकारांबद्दल विचारा!';
    
    speak(greeting, currentLanguage);
    
    // Simulate listening for 3 seconds
    setTimeout(() => {
      setIsListening(false);
      Alert.alert(
        'Voice Assistant',
        'Voice feature will be available soon! For now, you can explore letters, numbers, and shapes.',
        [{ text: 'OK' }]
      );
    }, 3000);
  };

  const toggleLanguage = () => {
    const newLang = currentLanguage === 'en' ? 'mr' : 'en';
    setCurrentLanguage(newLang);
    
    const announcement = newLang === 'en' 
      ? 'Language changed to English'
      : 'भाषा मराठीमध्ये बदलली';
    
    speak(announcement, newLang);
  };

  const navigateToSection = (section: string) => {
    const announcements = {
      letters: {
        en: 'Opening letters section. Let us learn A B C D!',
        mr: 'अक्षरे विभाग उघडत आहे. आपण अ ब क ड शिकूया!'
      },
      numbers: {
        en: 'Opening numbers section. Let us count together!',
        mr: 'संख्या विभाग उघडत आहे. आपण एकत्र मोजूया!'
      },
      shapes: {
        en: 'Opening shapes section. Let us learn about circles and squares!',
        mr: 'आकार विभाग उघडत आहे. आपण वर्तुळ आणि चौरसांबद्दल शिकूया!'
      },
      books: {
        en: 'Opening story books. Story time!',
        mr: 'कथांची पुस्तके उघडत आहे. कथेची वेळ!'
      },
      quiz: {
        en: 'Opening quiz section. Let us test what you learned!',
        mr: 'प्रश्नमंजुषा उघडत आहे. तुम्ही काय शिकलात ते पाहूया!'
      }
    };

    speak(announcements[section][currentLanguage], currentLanguage);
    
    // For now, show alert - later these will navigate to actual sections
    setTimeout(() => {
      Alert.alert(
        'Coming Soon!',
        `${section.charAt(0).toUpperCase() + section.slice(1)} section will be available soon!`,
        [{ text: 'OK' }]
      );
    }, 2000);
  };

  const renderCard = (
    icon: keyof typeof Ionicons.glyphMap,
    title: string,
    subtitle: string,
    onPress: () => void,
    color: string
  ) => (
    <TouchableOpacity
      style={[styles.card, { backgroundColor: color }]}
      onPress={onPress}
      activeOpacity={0.8}
    >
      <View style={styles.cardIconContainer}>
        <Ionicons name={icon} size={48} color="white" />
      </View>
      <Text style={styles.cardTitle}>{title}</Text>
      <Text style={styles.cardSubtitle}>{subtitle}</Text>
    </TouchableOpacity>
  );

  const content = {
    en: {
      title: 'Class 1 Learning',
      subtitle: 'Let\'s Learn Together!',
      letters: { title: 'ABCD', subtitle: 'Learn Letters' },
      numbers: { title: 'Numbers', subtitle: '1 to 20' },
      shapes: { title: 'Shapes', subtitle: 'Circle, Square' },
      books: { title: 'Stories', subtitle: 'Picture Books' },
      quiz: { title: 'Quiz Time', subtitle: 'Fun Questions' },
      voice: { title: 'Ask Me', subtitle: 'Voice Helper' }
    },
    mr: {
      title: 'इयत्ता १ शिक्षण',
      subtitle: 'आपण एकत्र शिकूया!',
      letters: { title: 'अ ब क ड', subtitle: 'अक्षरे शिका' },
      numbers: { title: 'संख्या', subtitle: '१ ते २०' },
      shapes: { title: 'आकार', subtitle: 'वर्तुळ, चौरस' },
      books: { title: 'कथा', subtitle: 'चित्र पुस्तके' },
      quiz: { title: 'प्रश्न वेळ', subtitle: 'मजेदार प्रश्न' },
      voice: { title: 'मला विचारा', subtitle: 'आवाज मदतनीस' }
    }
  };

  const currentContent = content[currentLanguage];

  return (
    <SafeAreaView style={styles.container}>
      <StatusBar style="dark" />
      
      {/* Header */}
      <View style={styles.header}>
        <Text style={styles.title}>{currentContent.title}</Text>
        <Text style={styles.subtitle}>{currentContent.subtitle}</Text>
        
        {/* Language Toggle */}
        <TouchableOpacity style={styles.languageButton} onPress={toggleLanguage}>
          <Text style={styles.languageFlag}>{languages.find(l => l.code === currentLanguage)?.flag}</Text>
          <Text style={styles.languageText}>{languages.find(l => l.code === currentLanguage)?.name}</Text>
        </TouchableOpacity>
      </View>

      {/* Main Content */}
      <ScrollView 
        style={styles.scrollView}
        contentContainerStyle={styles.scrollContent}
        showsVerticalScrollIndicator={false}
      >
        {/* Learning Sections */}
        <View style={styles.grid}>
          {renderCard(
            'text-outline',
            currentContent.letters.title,
            currentContent.letters.subtitle,
            () => navigateToSection('letters'),
            '#4CAF50'
          )}
          
          {renderCard(
            'calculator-outline',
            currentContent.numbers.title,
            currentContent.numbers.subtitle,
            () => navigateToSection('numbers'),
            '#FF9800'
          )}
          
          {renderCard(
            'shapes-outline',
            currentContent.shapes.title,
            currentContent.shapes.subtitle,
            () => navigateToSection('shapes'),
            '#9C27B0'
          )}
          
          {renderCard(
            'book-outline',
            currentContent.books.title,
            currentContent.books.subtitle,
            () => navigateToSection('books'),
            '#2196F3'
          )}
          
          {renderCard(
            'help-circle-outline',
            currentContent.quiz.title,
            currentContent.quiz.subtitle,
            () => navigateToSection('quiz'),
            '#F44336'
          )}
        </View>

        {/* Voice Assistant */}
        <View style={styles.voiceSection}>
          <TouchableOpacity
            style={[
              styles.voiceButton,
              isListening && styles.voiceButtonListening
            ]}
            onPress={handleVoiceAssistant}
            activeOpacity={0.8}
          >
            <Ionicons 
              name={isListening ? 'mic' : 'mic-outline'} 
              size={36} 
              color="white" 
            />
            <Text style={styles.voiceButtonText}>
              {currentContent.voice.title}
            </Text>
            <Text style={styles.voiceButtonSubtext}>
              {currentContent.voice.subtitle}
            </Text>
            {isListening && (
              <View style={styles.listeningIndicator}>
                <View style={styles.pulse} />
              </View>
            )}
          </TouchableOpacity>
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#F5F5F5',
  },
  header: {
    alignItems: 'center',
    paddingHorizontal: 20,
    paddingTop: 20,
    paddingBottom: 10,
    backgroundColor: 'white',
    borderBottomLeftRadius: 20,
    borderBottomRightRadius: 20,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  title: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#333',
    textAlign: 'center',
  },
  subtitle: {
    fontSize: 16,
    color: '#666',
    textAlign: 'center',
    marginTop: 5,
  },
  languageButton: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#E3F2FD',
    paddingHorizontal: 16,
    paddingVertical: 8,
    borderRadius: 20,
    marginTop: 15,
    minHeight: 44, // Minimum touch target
  },
  languageFlag: {
    fontSize: 20,
    marginRight: 8,
  },
  languageText: {
    fontSize: 16,
    fontWeight: '600',
    color: '#1976D2',
  },
  scrollView: {
    flex: 1,
  },
  scrollContent: {
    padding: 20,
    paddingBottom: 100,
  },
  grid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    justifyContent: 'space-between',
  },
  card: {
    width: (width - 60) / 2,
    aspectRatio: 1,
    borderRadius: 16,
    padding: 16,
    alignItems: 'center',
    justifyContent: 'center',
    marginBottom: 16,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.2,
    shadowRadius: 6,
    elevation: 4,
  },
  cardIconContainer: {
    marginBottom: 12,
  },
  cardTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: 'white',
    textAlign: 'center',
    marginBottom: 4,
  },
  cardSubtitle: {
    fontSize: 13,
    color: 'rgba(255, 255, 255, 0.9)',
    textAlign: 'center',
  },
  voiceSection: {
    alignItems: 'center',
    marginTop: 20,
  },
  voiceButton: {
    backgroundColor: '#673AB7',
    paddingHorizontal: 32,
    paddingVertical: 20,
    borderRadius: 25,
    alignItems: 'center',
    justifyContent: 'center',
    minWidth: 200,
    minHeight: 80,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 6 },
    shadowOpacity: 0.3,
    shadowRadius: 8,
    elevation: 6,
    position: 'relative',
  },
  voiceButtonListening: {
    backgroundColor: '#E91E63',
    transform: [{ scale: 1.05 }],
  },
  voiceButtonText: {
    fontSize: 18,
    fontWeight: 'bold',
    color: 'white',
    textAlign: 'center',
    marginTop: 8,
  },
  voiceButtonSubtext: {
    fontSize: 13,
    color: 'rgba(255, 255, 255, 0.9)',
    textAlign: 'center',
    marginTop: 4,
  },
  listeningIndicator: {
    position: 'absolute',
    top: -5,
    right: -5,
    left: -5,
    bottom: -5,
    borderRadius: 30,
    borderWidth: 3,
    borderColor: '#FF4081',
  },
  pulse: {
    position: 'absolute',
    top: -3,
    right: -3,
    left: -3,
    bottom: -3,
    borderRadius: 33,
    borderWidth: 2,
    borderColor: '#FF80AB',
    opacity: 0.6,
  },
});