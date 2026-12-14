package com.codenotfound.kafka.serializer;

import static org.assertj.core.api.Assertions.assertThat;

import java.util.HexFormat;

import org.junit.jupiter.api.Test;

import example.avro.User;

class AvroDeserializerTest {

  @Test
  void testDeserialize() {
    User user = User.newBuilder().setName("John Doe").setFavoriteColor("green")
        .setFavoriteNumber(null).build();

    byte[] data = HexFormat.of().parseHex("104A6F686E20446F6502000A677265656E");

    try (AvroDeserializer<User> avroDeserializer = new AvroDeserializer<>(User.class)) {
      assertThat(avroDeserializer.deserialize("avro.t", data)).isEqualTo(user);
    }
  }
}
