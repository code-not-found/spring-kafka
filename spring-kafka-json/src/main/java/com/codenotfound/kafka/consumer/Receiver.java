package com.codenotfound.kafka.consumer;

import java.util.concurrent.CountDownLatch;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Component;

import com.codenotfound.model.Car;

@Component
public class Receiver {

  private static final Logger LOGGER = LoggerFactory.getLogger(Receiver.class);

  private final CountDownLatch latch = new CountDownLatch(1);

  private volatile Car receivedCar;

  public CountDownLatch getLatch() {
    return latch;
  }

  public Car getReceivedCar() {
    return receivedCar;
  }

  @KafkaListener(topics = "${app.topic.json}")
  public void receive(Car car) {
    LOGGER.info("received car='{}'", car);
    receivedCar = car;
    latch.countDown();
  }
}
