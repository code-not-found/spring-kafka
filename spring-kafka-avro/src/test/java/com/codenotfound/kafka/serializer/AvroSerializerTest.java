package com.codenotfound.kafka.serializer;

import static org.assertj.core.api.Assertions.assertThat;

import java.util.HexFormat;

import org.junit.jupiter.api.Test;

import example.avro.User;

class AvroSerializerTest {

  @Test
  void testSerialize() {
    User user = User.newBuilder().setName("John Doe").setFavoriteColor("green")
        .setFavoriteNumber(null).build();

    try (AvroSerializer<User> avroSerializer = new AvroSerializer<>()) {
      assertThat(avroSerializer.serialize("avro.t", user))
          .isEqualTo(HexFormat.of().parseHex("104A6F686E20446F6502000A677265656E"));
    }
  }

  @Test
  void testSerializeNull() {
    try (AvroSerializer<User> avroSerializer = new AvroSerializer<>()) {
      assertThat(avroSerializer.serialize("avro.t", null)).isNull();
    }
  }
}
