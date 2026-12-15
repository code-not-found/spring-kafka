package com.codenotfound.kafka.serializer;

import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;

import org.apache.avro.util.ClassSecurityValidator;

/**
 * Since Avro 1.12.2 only a small set of classes is trusted when Avro resolves a class from a schema
 * name. This helper adds the generated Avro classes that are (de)serialized to the trusted classes.
 */
final class TrustedAvroClasses {

  private static final Set<Class<?>> TRUSTED = ConcurrentHashMap.newKeySet();

  private TrustedAvroClasses() {
  }

  static void trust(Class<?> avroClass) {
    if (avroClass != null && TRUSTED.add(avroClass)) {
      ClassSecurityValidator.setGlobal(ClassSecurityValidator.composite(
          ClassSecurityValidator.getGlobal(), ClassSecurityValidator.builder().add(avroClass).build()));
    }
  }
}
