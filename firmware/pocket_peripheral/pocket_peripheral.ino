// Bench prototype only. Non-sensitive BLE events, no clinical readings.
#include <Arduino.h>
#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLEUtils.h>
#include <BLE2902.h>
#include <atomic>

constexpr int BUTTON_PIN = 19;
constexpr uint32_t DEBOUNCE_MS = 40;
constexpr uint32_t HEARTBEAT_MS = 1000;
constexpr char SERVICE_UUID[] = "9f4a0001-7c38-4b3e-9f51-8cdbb240a101";
constexpr char EVENT_UUID[] = "9f4a0002-7c38-4b3e-9f51-8cdbb240a101";
BLECharacteristic* events = nullptr;
std::atomic<bool> connected{false};
std::atomic<bool> restartAdvertising{false};
uint16_t sequence = 0;
uint32_t lastHeartbeat = 0, lastChange = 0;
bool rawButton = HIGH, stableButton = HIGH;

class ServerCallbacks : public BLEServerCallbacks {
  void onConnect(BLEServer*) override { connected.store(true); }
  void onDisconnect(BLEServer*) override {
    connected.store(false);
    restartAdvertising.store(true);
  }
};

void sendEvent(uint8_t kind) {
  if (!connected.load()) return;
  uint8_t frame[] = {1, kind, uint8_t(sequence & 0xff), uint8_t(sequence >> 8)};
  ++sequence;
  events->setValue(frame, sizeof(frame));
  events->notify();
}

void setup() {
  Serial.begin(115200);
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  rawButton = stableButton = digitalRead(BUTTON_PIN);
  BLEDevice::init("PocketAI-Bench");
  BLEServer* server = BLEDevice::createServer();
  server->setCallbacks(new ServerCallbacks());
  BLEService* service = server->createService(SERVICE_UUID);
  events = service->createCharacteristic(EVENT_UUID, BLECharacteristic::PROPERTY_NOTIFY);
  events->addDescriptor(new BLE2902());
  service->start();
  BLEAdvertising* advertising = BLEDevice::getAdvertising();
  advertising->addServiceUUID(SERVICE_UUID);
  advertising->setScanResponse(true);
  advertising->start();
}

void loop() {
  if (restartAdvertising.exchange(false)) {
    if (!connected.load()) BLEDevice::startAdvertising();
  }
  uint32_t now = millis();
  bool raw = digitalRead(BUTTON_PIN);
  if (raw != rawButton) { rawButton = raw; lastChange = now; }
  if (rawButton != stableButton && uint32_t(now - lastChange) >= DEBOUNCE_MS) {
    stableButton = rawButton;
    if (stableButton == LOW) sendEvent(2);
  }
  if (uint32_t(now - lastHeartbeat) >= HEARTBEAT_MS) {
    lastHeartbeat = now;
    sendEvent(1);
  }
  delay(5);
}
