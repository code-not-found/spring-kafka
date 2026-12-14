package com.codenotfound.kafka.consumer;

import java.util.concurrent.CountDownLatch;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Component;

import example.avro.User;

@Component
public class Receiver {

  private static final Logger LOGGER = LoggerFactory.getLogger(Receiver.class);

  private final CountDownLatch latch = new CountDownLatch(1);

  private volatile User receivedUser;

  public CountDownLatch getLatch() {
    return latch;
  }

  public User getReceivedUser() {
    return receivedUser;
  }

  @KafkaListener(topics = "${app.topic.avro}")
  public void receive(User user) {
    LOGGER.info("received user='{}'", user);
    receivedUser = user;
    latch.countDown();
  }
}
