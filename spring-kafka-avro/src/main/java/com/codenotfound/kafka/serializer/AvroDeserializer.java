package com.codenotfound.kafka.serializer;

import java.util.Arrays;
import java.util.HexFormat;
import java.util.Map;

import org.apache.avro.io.Decoder;
import org.apache.avro.io.DecoderFactory;
import org.apache.avro.specific.SpecificDatumReader;
import org.apache.avro.specific.SpecificRecordBase;
import org.apache.kafka.common.errors.SerializationException;
import org.apache.kafka.common.serialization.Deserializer;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public class AvroDeserializer<T extends SpecificRecordBase> implements Deserializer<T> {

  // consumer property with the class name of the Avro object to deserialize to
  public static final String TARGET_TYPE_CONFIG = "avro.value.type";

  private static final Logger LOGGER = LoggerFactory.getLogger(AvroDeserializer.class);

  private Class<T> targetType;

  // used by Kafka, the target type is read from the TARGET_TYPE_CONFIG property
  public AvroDeserializer() {
  }

  public AvroDeserializer(Class<T> targetType) {
    this.targetType = targetType;
  }

  @SuppressWarnings("unchecked")
  @Override
  public void configure(Map<String, ?> configs, boolean isKey) {
    Object type = configs.get(TARGET_TYPE_CONFIG);
    if (type != null) {
      try {
        targetType = (Class<T>) Class.forName(type.toString());
      } catch (ClassNotFoundException ex) {
        throw new IllegalArgumentException(
            "Can't find the Avro class '" + type + "' set in " + TARGET_TYPE_CONFIG, ex);
      }
    }
  }

  @Override
  public T deserialize(String topic, byte[] data) {
    if (data == null) {
      return null;
    }

    TrustedAvroClasses.trust(targetType);
    LOGGER.debug("data='{}'", HexFormat.of().withUpperCase().formatHex(data));

    try {
      // the schema to decode with is retrieved from the target type
      SpecificDatumReader<T> datumReader = new SpecificDatumReader<>(targetType);
      Decoder decoder = DecoderFactory.get().binaryDecoder(data, null);

      T result = datumReader.read(null, decoder);

      LOGGER.debug("deserialized data='{}'", result);
      return result;
    } catch (Exception ex) {
      throw new SerializationException("Can't deserialize data '" + Arrays.toString(data)
          + "' from topic '" + topic + "'", ex);
    }
  }
}
