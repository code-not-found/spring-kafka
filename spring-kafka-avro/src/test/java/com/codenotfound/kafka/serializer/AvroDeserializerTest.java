package com.codenotfound.kafka.serializer;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import java.util.HexFormat;
import java.util.Map;

import org.apache.kafka.common.errors.SerializationException;
import org.junit.jupiter.api.Test;

import example.avro.User;

class AvroDeserializerTest {

  private static final byte[] JOHN_DOE =
      HexFormat.of().parseHex("104A6F686E20446F6502000A677265656E");

  private final User user = User.newBuilder().setName("John Doe").setFavoriteColor("green")
      .setFavoriteNumber(null).build();

  @Test
  void testDeserialize() {
    try (AvroDeserializer<User> avroDeserializer = new AvroDeserializer<>(User.class)) {
      assertThat(avroDeserializer.deserialize("avro.t", JOHN_DOE)).isEqualTo(user);
    }
  }

  @Test
  void testDeserializeWithConfiguredType() {
    try (AvroDeserializer<User> avroDeserializer = new AvroDeserializer<>()) {
      avroDeserializer.configure(
          Map.of(AvroDeserializer.TARGET_TYPE_CONFIG, User.class.getName()), false);

      assertThat(avroDeserializer.deserialize("avro.t", JOHN_DOE)).isEqualTo(user);
    }
  }

  @Test
  void testConfigureWithUnknownType() {
    try (AvroDeserializer<User> avroDeserializer = new AvroDeserializer<>()) {
      Map<String, String> configs =
          Map.of(AvroDeserializer.TARGET_TYPE_CONFIG, "example.avro.Unknown");

      assertThatThrownBy(() -> avroDeserializer.configure(configs, false))
          .isInstanceOf(IllegalArgumentException.class);
    }
  }

  @Test
  void testDeserializeNull() {
    try (AvroDeserializer<User> avroDeserializer = new AvroDeserializer<>(User.class)) {
      assertThat(avroDeserializer.deserialize("avro.t", null)).isNull();
    }
  }

  @Test
  void testDeserializeInvalidData() {
    try (AvroDeserializer<User> avroDeserializer = new AvroDeserializer<>(User.class)) {
      byte[] invalidData = {(byte) 0xFF};

      assertThatThrownBy(() -> avroDeserializer.deserialize("avro.t", invalidData))
          .isInstanceOf(SerializationException.class);
    }
  }
}
