package com.codenotfound.kafka.serializer;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.util.HexFormat;

import org.apache.avro.io.BinaryEncoder;
import org.apache.avro.io.DatumWriter;
import org.apache.avro.io.EncoderFactory;
import org.apache.avro.specific.SpecificDatumWriter;
import org.apache.avro.specific.SpecificRecordBase;
import org.apache.kafka.common.errors.SerializationException;
import org.apache.kafka.common.serialization.Serializer;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public class AvroSerializer<T extends SpecificRecordBase> implements Serializer<T> {

  private static final Logger LOGGER = LoggerFactory.getLogger(AvroSerializer.class);

  @Override
  public byte[] serialize(String topic, T data) {
    if (data == null) {
      return null;
    }

    LOGGER.debug("data='{}'", data);
    TrustedAvroClasses.trust(data.getClass());

    try (ByteArrayOutputStream byteArrayOutputStream = new ByteArrayOutputStream()) {
      BinaryEncoder binaryEncoder =
          EncoderFactory.get().binaryEncoder(byteArrayOutputStream, null);

      DatumWriter<T> datumWriter = new SpecificDatumWriter<>(data.getSchema());
      datumWriter.write(data, binaryEncoder);

      binaryEncoder.flush();
      byte[] result = byteArrayOutputStream.toByteArray();

      LOGGER.debug("serialized data='{}'", HexFormat.of().withUpperCase().formatHex(result));
      return result;
    } catch (IOException ex) {
      throw new SerializationException(
          "Can't serialize data='" + data + "' for topic='" + topic + "'", ex);
    }
  }
}
